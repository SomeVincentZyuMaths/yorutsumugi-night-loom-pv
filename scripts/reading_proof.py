"""Verify the reading layer and compare identical decoded source frames, not two different animation poses."""
import argparse,hashlib,json,os,subprocess,tempfile
from fractions import Fraction
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from project import ROOT,OUT,LYRIC,STUDY,TITLE,MOVIE,OLD_MOVIE
from direction import Camera
from film import Film
from romaji import ja_key
from typecase import find_font

PROOF=OUT/'01m39s 排版对照.jpg'
CLIP=OUT/'先看这12秒 - 宋体与罗马音.mp4'


def check_layout(f=None,dest=None):
    if f is None:f=Film(640,360)
    c=f.c;raw=c.glyph;read=f.reading_line;state=['ja'];boxes=[]
    sc=ROOT/'assets/fonts/NightLoomSongSC.ttf';scfont=ImageFont.truetype(str(sc),80)
    missingmask=bytes(scfont.getmask(chr(0xe000)));zhchars={ch for q in f.score.cues for ch in q.zh if not ch.isspace()}
    assert all(bytes(scfont.getmask(ch))!=missingmask for ch in zhchars),'Missing simplified Chinese glyph'
    def reading(*args):
        state[0]='roman'
        try:return read(*args)
        finally:state[0]='ja'
    def glyph(ch,x,y,sz,col,face='jp',angle=0.):
        n=len(c.records);result=raw(ch,x,y,sz,col,face,angle)
        if n!=len(c.records) and face in ('jp','display','italic','cn') and col[3]>.18:
            X,Y,W,H,*z=c.records[-1];cs,sn=z[-2:];dx=(abs(cs)*W+abs(sn)*H)/2;dy=(abs(sn)*W+abs(cs)*H)/2
            boxes.append(('zh' if face=='cn' else state[0],(X-dx,Y-dy,X+dx,Y+dy)))
        return result
    c.glyph=glyph;f.reading_line=reading;total=0;words=0;gaps={'ja-roman':9999.,'roman-zh':9999.,'ja-zh':9999.}
    for q,row in zip(f.score.cues,f.readings):
        assert ja_key(''.join(t[0] for t in q.glyphs))==ja_key(''.join(w['ja'] for w in row['words']));words+=len(row['words'])
        for i,w in enumerate(row['words']):
            assert q.start-.001<=w['start']<w['end']<=q.end+.002 and (i==0 or w['start']>=row['words'][i-1]['end']-.003),(q.idx,w)
        times={q.start+min(.18,(q.end-q.start)/2),q.end-.07,(q.start+q.end)/2}|{(w['start']+w['end'])/2 for w in row['words']}
        for t in times:
            c.begin();boxes.clear();energy,_,_,beat=f.score.at(t);f.caption(q,t,Camera(t,f.score,energy,beat),1.)
            layers={k:[z for l,z in boxes if l==k] for k in ('ja','roman','zh')};assert all(layers.values())
            for _,(x0,y0,x1,y1) in boxes:assert 30<x0<x1<1890 and 205<y0<y1<924,(q.idx,t,x0,y0,x1,y1)
            for k1,k2 in [('ja','roman'),('roman','zh'),('ja','zh')]:
                for x0,y0,x1,y1 in layers[k1]:
                    for u0,v0,u1,v1 in layers[k2]:
                        if min(x1,u1)>max(x0,u0):
                            gap=v0-y1;assert gap>=5,(q.idx+1,t,k1,k2,gap);key=k1+'-'+k2;gaps[key]=min(gaps[key],gap)
            total+=1
    assert len(f.readings)==(LYRIC/f'{TITLE}.ja-romaji-zh.srt').read_text(encoding='utf8').count(' --> ')==30
    report={'single_cues':30,'matched_album_lines':28,'timed_word_groups':words,'layout_samples':total,'minimum_vertical_clearance_px_for_overlapping_x':{k:round(v,1) for k,v in gaps.items()},'unique_zh_glyphs':len(zhchars),'cn_font':'Night Loom Song SC / Noto Serif SC, weight 580','cn_font_sha256':hashlib.sha256(sc.read_bytes()).hexdigest()}
    f.reading_line=read;c.glyph=raw
    if dest is None:dest=STUDY/'03-核验'
    dest.mkdir(parents=True,exist_ok=True);(dest/'三层文字边界.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8');print(report,flush=True);return report


def media():
    from verify import read_frame
    shot=99.8;after=read_frame(MOVIE,shot,1920,1080);after.save(OUT/'01m39s 新版实帧.jpg',quality=96,subsampling=0)
    if OLD_MOVIE.is_file():
        before=read_frame(OLD_MOVIE,shot,1920,1080);frames=[before,after];board=Image.new('RGB',(1960,925),'#101b2a');d=ImageDraw.Draw(board);wind=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
        cnfont=find_font('YORU_PROOF_FONT',wind/'msyh.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc');cf=ImageFont.truetype(cnfont,29);sm=ImageFont.truetype(cnfont,19)
        for i,(label,frame) in enumerate(zip(['旧版  /  无罗马音','新版  /  简体宋体 + 同步罗马音'],frames)):
            x=22+978*i;d.text((x,15),label,font=cf,fill='#f3ead7');d.text((x+940,24),'01:39.800',font=sm,anchor='ra',fill='#e59170');board.paste(frame.resize((936,527),Image.Resampling.LANCZOS),(x,66))
            d.text((x,608),'读音区域  /  原像素局部',font=sm,fill='#d6bf9f');board.paste(frame.crop((100,648,1036,750)),(x,640))
            d.text((x,765),'中文译文  /  原像素局部',font=sm,fill='#d6bf9f');board.paste(frame.crop((492,815,1428,915)),(x,797))
        board.save(PROOF,quality=95,subsampling=0,optimize=True)
    make_preview(MOVIE,CLIP)
    print('Decoded 01:39.800 from master; 12.000s audio/video sample, 720 frames.',flush=True)


def check_preview(path):
    from editions import probe
    streams=probe(path)['streams'];v=next(s for s in streams if s['codec_type']=='video');a=next(s for s in streams if s['codec_type']=='audio')
    assert (v['width'],v['height'],Fraction(v['r_frame_rate']),int(v['nb_frames']))==(1280,720,60,720)
    assert all(abs(float(s['duration'])-12)<.02 and abs(float(s['start_time']))<.02 for s in (v,a))


def make_preview(master,clip,*,runtime=None):
    if clip.is_file() and clip.stat().st_mtime_ns>=master.stat().st_mtime_ns:
        check_preview(clip);return
    # Re-running after a new master should never quietly show the old typography.
    if runtime is None:runtime=STUDY/'.runtime'
    runtime.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=runtime,prefix='preview-') as d:
        candidate=Path(d)/'clip.mp4'
        subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-ss','94.5','-i',str(master),'-t','12','-map','0:v:0','-map','0:a:0','-map_chapters','-1','-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(candidate)],check=True)
        check_preview(candidate);os.replace(candidate,clip)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--layout',action='store_true');ap.add_argument('--media',action='store_true');options=ap.parse_args()
    if options.layout or not options.media:check_layout()
    if options.media:media()
