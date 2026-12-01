"""Offline render. Default is a complete 1080p60 film; originals remain untouched."""
import argparse
import collections
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

from film import Film
from project import AUDIO,MOVIE,WORK
from chapters import ffmeta


def nvenc_ok():
    p=subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=256x144:d=0.08','-frames:v','1','-c:v','h264_nvenc','-f','null','-'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    return p.returncode==0


def encode(film,start,end,fps,out,codec,replace,*,work=WORK,chapter_text=None,title=None):
    work.mkdir(parents=True,exist_ok=True);out=out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists() and not replace:raise SystemExit('Output already exists. Choose a new --out, or pass --replace: '+str(out))
    g=film.g; n=round((end-start)*fps); exact=n/fps; temp=work / ('encode-'+uuid.uuid4().hex+'.mp4')
    hw=nvenc_ok() if codec=='auto' else codec=='nvenc'
    video=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','18','-b:v','0','-maxrate','26M','-bufsize','48M','-spatial-aq','1','-aq-strength','8','-bf','3'] if hw else ['-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p']
    cmd=['ffmpeg','-v','warning','-nostdin','-y','-f','rawvideo','-pixel_format','nv12','-video_size',f'{g.w}x{g.h}','-framerate',str(fps),'-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-i','pipe:0','-ss',f'{start:.6f}','-i',str(AUDIO),'-t',f'{exact:.7f}','-map','0:v:0','-map','1:a:0',*video,'-profile:v','high','-g',str(round(fps*2)),'-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=よるつむぎ — 夜纺 | NIGHT LOOM','-metadata','artist=MIMI feat. 初音ミク',str(temp)]
    if title is not None:cmd[cmd.index('-metadata')+1]='title='+title
    chapterfile=temp.with_suffix('.ffmeta');chapterfile.write_bytes((ffmeta(start,end) if chapter_text is None else chapter_text).encode('utf8')); at=cmd.index('-t');cmd[at:at]=['-f','ffmetadata','-i',str(chapterfile),'-map_chapters','2']
    slots=[g.ctx.buffer(reserve=g.w*g.h*3//2,dynamic=True) for _ in range(3)];queue=collections.deque();t0=time.monotonic()
    stream=subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=2**20);print(f'GPU: {g.ctx.info["GL_RENDERER"]}; encoder: {"NVENC" if hw else "x264"}; {g.w}x{g.h} {fps} fps, {n} frames',flush=True)
    try:
        for i in range(n):
            film.draw(start+i/fps);buf=slots[i%3];g.nv12(buf);queue.append(buf)
            if len(queue)==3:stream.stdin.write(queue.popleft().read())
            if i and i%(fps*10)==0:print(f'{i}/{n} ({i/n:.0%}), {i/(time.monotonic()-t0):.1f} fps',flush=True)
        while queue:stream.stdin.write(queue.popleft().read())
        stream.stdin.close();rc=stream.wait();
        if rc:raise RuntimeError(f'ffmpeg failed: {rc}')
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(temp)]));v=next(x for x in probe['streams'] if x['codec_type']=='video');a=next(x for x in probe['streams'] if x['codec_type']=='audio')
        assert int(v['nb_frames'])==n and abs(float(v['duration'])-exact)<.02 and abs(float(a['duration'])-exact)<.06,(v['nb_frames'],v['duration'],a['duration'])
        if out.exists() and not replace:raise FileExistsError(out)
        if temp.drive==out.drive:os.replace(temp,out)
        else:shutil.move(str(temp),str(out))
        print(f'Wrote {out} ({out.stat().st_size/2**20:.1f} MiB); {time.monotonic()-t0:.1f}s elapsed.',flush=True)
    finally:
        if stream.poll() is None:stream.kill();stream.wait()
        if not stream.stdin.closed:stream.stdin.close()
        for buf in slots:buf.release()
        if temp.exists():temp.unlink()
        chapterfile.unlink(missing_ok=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--size',default='1920x1080');ap.add_argument('--fps',type=int,default=60);ap.add_argument('--start',type=float,default=0.);ap.add_argument('--end',type=float);ap.add_argument('--out',type=Path,default=MOVIE);ap.add_argument('--encoder',choices=['auto','nvenc','x264'],default='auto');ap.add_argument('--replace',action='store_true');ap.add_argument('--stills',help='Comma-separated timestamps; bypass encoding.');ap.add_argument('--still-dir',type=Path,default=WORK/'stills');args=ap.parse_args()
    w,h=map(int,args.size.lower().split('x'));assert w%4==0 and h%2==0 and w*9==h*16 and args.fps>0
    f=Film(w,h);end=f.score.duration if args.end is None else args.end
    if args.stills:
        args.still_dir.mkdir(parents=True,exist_ok=True)
        for t in map(float,args.stills.split(',')):
            assert 0<=t<=f.score.duration;f.draw(t); f.g.still().save(args.still_dir/f'frame-{t:07.3f}.png')
    else:
        assert 0<=args.start<end<=f.score.duration+.001;encode(f,args.start,end,args.fps,args.out,args.encoder,args.replace)


if __name__=='__main__':main()
