"""V2.1 QC: measure sculpture ink against actual animated glyph coverage, not text boxes."""
import hashlib
import json
import subprocess
from types import SimpleNamespace

import moderngl as gl
import numpy as np

from direction import SHOTS, END, shot_at
from editions import current_share, probe
from glass import FULL, uniforms
from project import AUDIO, LYRIC, MOVIE as V2_MOVIE, OUT as V2_OUT
from reading_proof import check_layout, check_preview
from score import Score
from typecase import IDENTITY
from v21 import Film21, NAMES, OUT21, WORK21, owner
from v21_release import AUDIT, CLIP, COMPARE, ENGLISH, FRAME, MASTER, SHARE, START
from verify import alignment, movie_check, pcm, read_frame

SCAN=AUDIT/'线刻与字形逐帧.json'


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


# The reference glyph image is a separate full-resolution render made WITH the final
# print shader, before combining it with any decoration or wire. RG are respectively
# the unguarded/printed wire opacities, accumulated across every strand and visible plate.
# Read only small tiles back to CPU. 0.45 = visible type, 0.06 = 15/255 of wire opacity.
COUNT='''#version 330
uniform sampler2D wires,letters;out vec4 stat;
void main(){ivec2 s=textureSize(letters,0),base=16*ivec2(gl_FragCoord.xy);vec4 n=vec4(0.);
    for(int y=0;y<16;y++)for(int x=0;x<16;x++){ivec2 p=base+ivec2(x,y);
        if(any(greaterThanEqual(p,s))||texelFetch(letters,p,0).r<.45)continue;
        vec2 a=texelFetch(wires,p,0).rg;n.x+=step(.06,a.r);n.y+=step(.06,a.g);
        n.z=max(n.z,a.g);n.w+=1.;}stat=n;}'''


class ProbeFilm(Film21):
    def __init__(self):
        super().__init__();g=self.g;c=g.ctx;size=(g.w,g.h)
        self.wire_image=c.texture(size,2);self.wire_frame=c.framebuffer([self.wire_image]);self.glyph_image=c.texture(size,1);self.glyph_frame=c.framebuffer([self.glyph_image])
        self.tile=c.framebuffer([c.texture(((g.w+15)//16,(g.h+15)//16),4,dtype='f4')]);self.program=c.program(vertex_shader=FULL,fragment_shader=COUNT);self.vao=c.vertex_array(self.program,[])
        uniforms(self.program,wires=3,letters=4);g.wire['diagnostic'].value=True

    def paint(self,t,cam,energy,attack,bass,beat,stage):
        q,a=self.active_cue(t);g=self.g;c=g.ctx
        if q is None or a<.003:return
        caption,_=self.prepare_type(q,t,cam,a,stage,beat)
        # White glyphs at their actual output opacity. Do not count rules, dashes or furniture.
        letters=np.array([r for r in caption if not (r[4]<.00045 and r[5]<.00045)],dtype='f4')
        if not len(letters):return
        letters[:,8:11]=1.;self.glyph_frame.use();self.glyph_frame.clear();g.text(letters.tolist(),self.c.tex)
        self.wire_frame.use();self.wire_frame.clear();c.blend_func=(gl.ONE,gl.ONE_MINUS_SRC_COLOR)
        self.sculptures(t,cam,attack,bass,beat)
        c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);c.disable(gl.BLEND)
        self.tile.use();self.wire_image.use(3);self.glyph_image.use(4);self.vao.render(vertices=3)
        result=np.frombuffer(self.tile.read(components=4,dtype='f4',alignment=1),'f4').reshape(-1,4)
        self.measured.append((int(result[:,0].sum()),int(result[:,1].sum()),float(result[:,2].max()),int(result[:,3].sum())))
        c.enable(gl.BLEND)

    def sample(self,t):
        self.measured=[];self.draw(t);return self.measured


def audit():
    f=ProbeFilm();qs=f.score.cues
    changed=[q.idx+1 for q in qs if f.caption_shot(q)!=shot_at(q.start)]
    assert changed==[14] and SHOTS[f.owners[13]].side=='R' and SHOTS[f.owners[12]].side=='L'
    assert owner(SimpleNamespace(start=100.24,end=102.24))==5  # a true 1s/1s tie
    layout=check_layout(f,AUDIT)
    motifs=[]
    for j,s in enumerate(SHOTS):
        c=f.c;c.begin();c.view=IDENTITY;f.folio_name(j,s.palette);bounds=np.asarray(c.records)
        right=float(np.max(bounds[:,0]+bounds[:,2]/2));assert right<760
        motifs.append({'plate':j+1,'mesh':s.mesh,'name':NAMES[s.mesh],'right_px':round(right,1)})
    # Positive control: same mesh and camera at the user's timestamp, temporarily
    # feeding the OLD onset-based lane. The *unguarded* red channel must see the clash.
    correct=f.owners;f.owners=tuple(shot_at(q.start) for q in qs);old=f.sample(FRAME);f.owners=correct;new=f.sample(FRAME)
    raw_old=sum(r[0] for r in old);raw_new=sum(r[0] for r in new)
    assert raw_old>500 and raw_new<raw_old*.1,(raw_old,raw_new)
    rows=[dict(cue=q.idx+1,plate=f.owners[q.idx]+1,side=SHOTS[f.owners[q.idx]].side,frames=0,page_checks=0,raw_intersection_px=0,residual_px=0,max_residual_alpha=0.) for q in qs]
    transitions=0;active=0;intersections=0;examples=[]
    for i in range(round(END*60)):
        t=i/60;q,a=f.active_cue(t)
        if q is None or a<.003:continue
        samples=f.sample(t)
        if not samples:continue
        row=rows[q.idx];active+=1;row['frames']+=1;row['page_checks']+=len(samples)
        transitions+=any(abs(t-s.start)<=s.span/2 for s in SHOTS[1:]);hit=False
        for raw,leak,peak,glyphs in samples:
            row['raw_intersection_px']+=raw;row['residual_px']+=leak;row['max_residual_alpha']=max(row['max_residual_alpha'],peak);hit|=bool(raw)
            if leak and len(examples)<20:examples.append({'frame':i,'time':round(t,4),'cue':q.idx+1,'pixels':leak,'alpha':round(peak,4)})
        intersections+=hit
        if active%1500==0:print(f'Checked {active} lyric frames; frame {i}/11550',flush=True)
    assert all(r['frames'] for r in rows)
    for r in rows:r['max_residual_alpha']=round(r['max_residual_alpha'],5)
    result={'edition':'V2.1','raster':[1920,1080],'timeline_frames':11550,'visible_caption_frames':active,'visible_transition_frames':transitions,'frames_requiring_local_clearance':intersections,'printed_wire_pixels_above_threshold':sum(r['residual_px'] for r in rows),'thresholds':{'actual_glyph_alpha':.45,'visible_wire_alpha':.06},'method':'Independent full-resolution text ink versus accumulated wire opacity, before/after protection; both pages checked during paper wipes. Background thread and rules are not sculpture.','changed_cue_ownership':changed,'positive_control_at_102_100s':{'old_lane_wire_pixels':raw_old,'new_lane_before_local_clearance':raw_new},'font_roles':{k:f.c.font[k].getname()[0] for k in ('title21','label21')},'motifs':motifs,'reading_layer':layout,'cues':rows,'leak_examples':examples}
    save(SCAN,result);print(f'Lyric frames: {active}; transition frames: {transitions}; residual pixels: {result["printed_wire_pixels_above_threshold"]}; old/new control: {raw_old}/{raw_new}',flush=True)
    assert not examples,examples
    return result


def audio_hash(movie):
    return subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(movie),'-map','0:a:0','-c:a','copy','-f','streamhash','-hash','sha256','-'],text=True).strip().rsplit('=',1)[-1]


def verify():
    if not SCAN.is_file():audit()
    scan=json.loads(SCAN.read_text(encoding='utf8'));assert scan['printed_wire_pixels_above_threshold']==0 and len(scan['cues'])==30
    meta=json.loads((LYRIC/'source.json').read_text(encoding='utf8'));assert hashlib.sha256(AUDIO.read_bytes()).hexdigest()==meta['sha256']
    score=Score(WORK21);src=pcm(AUDIO);movies=[]
    for movie,w,h in ((MASTER,1920,1080),(SHARE,1280,720)):
        print('Decoding',movie.name,flush=True);r=movie_check(movie,w,h,score,True);r['audio_sync']=alignment(src,pcm(movie));r['aac_payload_sha256']=audio_hash(movie);movies.append(r)
    assert movies[0]['aac_payload_sha256']==movies[1]['aac_payload_sha256']
    assert len(probe(MASTER)['chapters'])==11 and COMPARE.is_file()==V2_MOVIE.is_file() and ENGLISH.is_file()
    check_preview(CLIP);clip=pcm(CLIP);preview_sync=[]
    for t in (.5,5.,10.5):
        i=round(t*8000);part=clip[i:i+8000];k=round((START+t)*8000);ref=src[k:k+8000];corr=float(np.corrcoef(ref,part)[0,1]);assert corr>.97,(t,corr);preview_sync.append(round(corr,6))
    preview_mad=[]
    for t in (96.,99.8,FRAME,105.):
        a=np.asarray(read_frame(CLIP,t-START,480,270),dtype='f4');b=np.asarray(read_frame(MASTER,t,480,270),dtype='f4');mad=float(np.abs(a-b).mean());assert mad<5.,(t,mad);preview_mad.append(round(mad,4))
    retained=[];old_hashes={};old_audio=None
    if V2_MOVIE.is_file():
        old_audio=audio_hash(V2_MOVIE);assert old_audio==movies[0]['aac_payload_sha256'],'The V2.1 audio differs from V2.'
        manifest=V2_OUT/'verification.json'
        if manifest.is_file():
            old_info=json.loads(manifest.read_text(encoding='utf8'))['movies']
            for movie in (V2_MOVIE,current_share()):
                with movie.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
                assert any(r['sha256']==digest for r in old_info);old_hashes[movie.name]=digest
        for j,t in enumerate((7.4,22.2,39.9,53.5,72.7,94.,110.5,130.5,140.7,158.5,183.7)):
            assert shot_at(t)==j;s=SHOTS[j];x,y=s.art
            crop=(round((x-215)/3),round((y-175)/3),round((x+215)/3),round((y+175)/3))
            a,b=[np.asarray(read_frame(m,t,640,360).crop(crop),dtype='f4') for m in (V2_MOVIE,MASTER)]
            mad=float(abs(a-b).mean());corr=float(np.corrcoef(a.ravel(),b.ravel())[0,1]);assert mad<4.5 and corr>.98,(j,mad,corr)
            retained.append({'plate':j+1,'mesh':s.mesh,'t':t,'art_rgb_MAD':round(mad,4),'correlation':round(corr,6)})
    compact={k:scan[k] for k in ('visible_caption_frames','visible_transition_frames','printed_wire_pixels_above_threshold','changed_cue_ownership','positive_control_at_102_100s','thresholds','font_roles')}
    report={'edition':'V2.1','movies':movies,'preview':{'frames':720,'duration_s':12,'absolute_interval_s':[94.5,106.5],'source_audio_correlations':preview_sync,'versus_master_rgb_MAD':preview_mad},'wire_and_type':compact,'V2_plate_camera_checks':retained,'preserved_V2_files':old_hashes,'V2_aac_payload_sha256':old_audio}
    save(OUT21/'verification.json',report);print('Both deliveries fully decoded; chapter and audio checks passed.',flush=True)


if __name__=='__main__':audit();verify()
