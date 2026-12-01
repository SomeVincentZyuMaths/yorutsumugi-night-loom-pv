"""Verify the released bitstreams and source synchronization. Contact sheet and cover come from the MP4, not the renderer."""
import argparse
import hashlib
import json
import os
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate
from project import AUDIO,LYRIC,MOVIE,OUT,ROOT,TITLE
from editions import current_share,probe
from chapters import NAMES
from direction import SHOTS,shot_at
from score import Score
from fetch import lrc_rows
from typecase import find_font


def read_frame(file,t,w,h):
    data=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-ss',f'{t:.6f}','-i',str(file),'-map','0:v:0','-an','-frames:v','1','-vf',f'scale={w}:{h}:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-'])
    return Image.frombytes('RGB',(w,h),data)


def pcm(src):
    data=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(src),'-map','0:a:0','-vn','-ac','1','-ar','8000','-f','f32le','-'])
    return np.frombuffer(data,dtype='<f4')


def alignment(one,two):
    result=[];sr=8000;pad=640
    for t in (4.2,34.8,68.2,100.4,125.1,151.8,186.3):
        i=round(t*sr);ref=one[i:i+sr];space=two[i-pad:i+sr+pad]
        dots=correlate(space,ref,mode='valid',method='fft');peak=int(np.argmax(dots));sample=space[peak:peak+len(ref)]
        coeff=float(np.dot(ref,sample)/np.sqrt(np.dot(ref,ref)*np.dot(sample,sample)))
        lag=(peak-pad)/sr*1000;assert abs(lag)<=24 and coeff>.94,(t,lag,coeff)
        result.append({'sample_s':t,'lag_ms':lag,'correlation':round(coeff,6)})
    return result


def movie_check(movie,w,h,score,decode=True):
    data=probe(movie);v=next(s for s in data['streams'] if s['codec_type']=='video');a=next(s for s in data['streams'] if s['codec_type']=='audio')
    fps=Fraction(v['avg_frame_rate']);dur=score.duration
    assert (v['width'],v['height'])==(w,h) and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and a['codec_name']=='aac' and a['channels']==2
    assert v['color_space']=='bt709' and v['color_range']=='tv' and fps==60 and int(v['nb_frames'])==round(dur*float(fps))
    assert abs(float(v['duration'])-dur)<.021 and abs(float(a['duration'])-dur)<.05
    assert len(data['chapters'])==len(NAMES) and all(abs(float(c['start_time'])-s.start)<.002 for c,s in zip(data['chapters'],SHOTS))
    if decode:subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(movie),'-map','0:v:0','-map','0:a:0','-f','null','-'],stdout=subprocess.DEVNULL,check=True)
    with movie.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    return {'file':str(movie.relative_to(ROOT)),'bytes':movie.stat().st_size,'sha256':digest,'resolution':[w,h],'fps':str(fps),'frames':int(v['nb_frames']),'video_s':float(v['duration']),'audio_s':float(a['duration']),'color':'BT.709 limited','chapters':len(data['chapters']),'decoded_all_frames':decode}


def visual_assets():
    cover=OUT/'よるつむぎ - 封面.jpg';sheet=OUT/'よるつむぎ - 分镜.jpg'
    read_frame(MOVIE,7.4,1920,1080).save(cover,quality=96,subsampling=0,optimize=True)
    ts=[7.4,22.2,39.9,44.5,53.5,72.7,94.,104.9,130.5,140.7,158.5,183.7]
    widths=464;hh=261; bg='#101b2a'; ink='#f5ebd7';muted='#b9c2c8';red='#ff8267'; margin=52;gutter=22
    w=margin*2+3*widths+2*gutter; step=317; header=139;board=Image.new('RGB',(w,header+4*step+28),bg);d=ImageDraw.Draw(board)
    wind=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts';mf=find_font('YORU_MONO_FONT',wind/'consola.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf');rf=find_font('YORU_ITALIC_FONT',wind/'georgiai.ttf','/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf')
    fonts={k:ImageFont.truetype(p,s) for k,p,s in [('t',rf,52),('m',mf,18),('s',mf,15),('i',rf,23)]}
    d.text((margin,22),'Night Loom',font=fonts['t'],fill=ink);d.text((margin+327,61),'FRAME INDEX   /   01',font=fonts['m'],fill=red)
    d.text((w-margin,50),'MIMI  /  HATSUNE MIKU',font=fonts['m'],fill=ink,anchor='ra');d.text((w-margin,80),'1920 x 1080   /   60 FPS',font=fonts['s'],fill=muted,anchor='ra');d.line((margin,112,w-margin,112),fill='#59626a',width=1)
    for i,t in enumerate(ts):
        x=margin+(i%3)*(widths+gutter);y=header+(i//3)*step;frame=read_frame(MOVIE,t,widths,hh);board.paste(frame,(x,y));j=shot_at(t)
        d.text((x,y+hh+9),f'{j+1:02d}',font=fonts['m'],fill=red);d.text((x+39,y+hh+4),SHOTS[j].name,font=fonts['i'],fill=ink)
        d.text((x+widths,y+hh+11),f'{int(t)//60:02d}:{t%60:04.1f}',font=fonts['s'],fill=muted,anchor='ra')
    board.save(sheet,quality=94,subsampling=0,optimize=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--fast',action='store_true',help='Skip full decode, but still check metadata, sync and images.');ap.add_argument('--with-share',action='store_true');opts=ap.parse_args()
    score=Score();src=pcm(AUDIO);meta=json.loads((LYRIC/'source.json').read_text(encoding='utf8'));assert hashlib.sha256(AUDIO.read_bytes()).hexdigest()==meta['sha256']
    srt=(LYRIC/f'{TITLE}.ja-zh.srt').read_text(encoding='utf8'); dual=lrc_rows((LYRIC/f'{TITLE}.ja-zh.lrc').read_text(encoding='utf8'))
    assert len(score.cues)==srt.count(' --> ')==len(dual)==30 and all('／' in t for _,t,_ in dual)
    for q in score.cues:
        assert q.zh and q.glyphs and 0<=q.start<q.end<=score.duration and all(q.start-.01<=st<q.end+.01 for ch,st,d in q.glyphs)
    report={'source_s':score.duration,'source_song_id':meta['song_id'],'bpm_measured':round(60/score.period,3),'bilingual_lines':len(dual),'yrc_display_characters':sum(len(q.glyphs) for q in score.cues),'movies':[]}
    from reading_proof import check_layout
    report['reading_layer']=check_layout()
    for f,w,h in [(MOVIE,1920,1080)]+([(current_share(),1280,720)] if opts.with_share else []):
        print('Checking',f.name,flush=True);r=movie_check(f,w,h,score,not opts.fast);r['audio_sync']=alignment(src,pcm(f));report['movies'].append(r)
    # Compare actual decoded frames at non-adjacent instants inside each kind of movement.
    motion=[]
    for t in [7.,42.9,76.6,104.2,145.5,184.4]:
        a,b=[np.asarray(read_frame(MOVIE,at,320,180),dtype='f4') for at in (t,t+.56)];diff=float(np.abs(a-b).mean());assert diff>.55,(t,diff);motion.append({'t':t,'rgb_MAD':round(diff,3)})
    report['motion_samples']=motion;visual_assets();(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    for r in report['movies']:
        print(r['resolution'],r['frames'],r['video_s'],r['audio_s'],'max audio lag (ms)',max(abs(x['lag_ms']) for x in r['audio_sync']),'min correlation',min(x['correlation'] for x in r['audio_sync']))
    print('Master-derived cover and frame index written.',flush=True)


if __name__=='__main__':main()
