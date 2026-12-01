"""Build just V2.1. Run 'preview' first, or 'all' for a verified release. Never writes into V2/V3."""
import argparse
import os
import subprocess
import uuid
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from editions import probe
from project import MOVIE as V2_MOVIE
from reading_proof import check_preview, make_preview
from render import encode, nvenc_ok
from typecase import find_font
from v21 import END, Film21, OUT21, STUDY21, WORK21
from verify import read_frame

MASTER=OUT21/'夜纺 V2.1 - 1080p60.mp4'
SHARE=OUT21/'夜纺 V2.1 - 720p60.mp4'
CLIP=OUT21/'先看这12秒 - V2.1.mp4'
COMPARE=OUT21/'01m42s100 - V2与V2.1同帧对照.jpg'
ENGLISH=OUT21/'02m00s - 英文标识 720p.png'
SAMPLES=STUDY21/'试排'
AUDIT=STUDY21/'核验'
START,STOP,FRAME=94.5,106.5,102.1


def proof(new,offset=0.):
    """Use decoded movie frames on BOTH sides; offset is zero for the full master."""
    SAMPLES.mkdir(parents=True,exist_ok=True)
    after=read_frame(new,FRAME-offset,1280,720)
    after.save(SAMPLES/'01m42s100 - 新版实帧.png')
    if not V2_MOVIE.is_file():
        print('No released V2 master; saved V2.1 frame only.');return
    old=read_frame(V2_MOVIE,FRAME,1280,720)
    w,h=1840,694;board=Image.new('RGB',(w,h),'#1e1822');d=ImageDraw.Draw(board)
    wind=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    def font(env,f,sz):return ImageFont.truetype(find_font(env,wind/f),sz)
    mast=font('YORU_TITLE_FONT','pala.ttf',39);small=font('YORU_LABEL_FONT','corbel.ttf',23)
    cn=font('YORU_PROOF_FONT','msyh.ttc',19)
    ink,soft,accent='#f1e2d4','#c0acaf','#efa38c'
    d.text((31,15),'Night Loom',font=mast,fill=ink);d.text((264,36),'EDITION STUDY   /   02.1',font=small,fill=accent)
    d.text((w-31,38),'01:42.100  /  FRAME 6126  /  60 FPS',font=small,fill=soft,anchor='ra')
    d.line((31,80,w-31,80),fill='#66525c',width=1)
    for x,img,title,sub in [(32,old,'V2','旧版 · 三叶结与歌词挤在左侧'),(932,after,'V2.1','新版 · 三叶结留左，日文与罗马音在右')]:
        d.text((x,92),title,font=small,fill=accent);d.text((x+74,93),sub,font=cn,fill=ink)
        board.paste(img.resize((876,493),Image.Resampling.LANCZOS),(x,132))
    d.text((32,648),'PLATE 07   /   TENSION',font=small,fill=soft)
    d.text((w-32,647),'同一时刻、同一运镜；没有挪动歌词时间。',font=cn,fill=ink,anchor='ra')
    board.save(COMPARE,quality=95,subsampling=0,optimize=True)


def preview(replace):
    f=Film21(1280,720);SAMPLES.mkdir(parents=True,exist_ok=True)
    for t in (99.8,101.15,101.3,102.1,120.,140.7,158.5):
        f.draw(t);f.g.still().save(SAMPLES/f'{t:07.3f}.png')
    encode(f,START,STOP,60,CLIP,'auto',replace,work=WORK21,chapter_text=';FFMETADATA1\n',title='夜纺 V2.1 — 12秒预览')
    check_preview(CLIP);proof(CLIP,START)


def master(replace):
    f=Film21(1920,1080);assert f.score.duration==END
    encode(f,0.,END,60,MASTER,'auto',replace,work=WORK21,title='よるつむぎ — 夜纺 | NIGHT LOOM V2.1')


def share(replace):
    if SHARE.exists() and not replace:raise FileExistsError(SHARE)
    WORK21.mkdir(parents=True,exist_ok=True);tmp=WORK21/f'share-{uuid.uuid4().hex}.mp4'
    enc=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','24','-b:v','2600k','-maxrate','3400k','-bufsize','5600k','-spatial-aq','1','-aq-strength','6'] if nvenc_ok() else ['-c:v','libx264','-preset','fast','-crf','22','-maxrate','3400k','-bufsize','5600k']
    try:
        subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-map_metadata','0','-map_chapters','0','-vf','scale=1280:720:flags=lanczos',*enc,'-profile:v','high','-g','120','-c:a','copy','-movflags','+faststart',str(tmp)],check=True)
        data=probe(tmp);v=next(s for s in data['streams'] if s['codec_type']=='video')
        assert (v['width'],v['height'],int(v['nb_frames']),len(data['chapters']))==(1280,720,11550,11)
        if replace:os.replace(tmp,SHARE)
        else:tmp.rename(SHARE)
    finally:tmp.unlink(missing_ok=True)
    print('Wrote',SHARE,flush=True)


def proofs():
    # Once the master exists the public preview is its actual cut, not a second render.
    make_preview(MASTER,CLIP,runtime=WORK21)
    proof(MASTER);read_frame(SHARE,120.,1280,720).save(ENGLISH)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('action',choices=['preview','master','share','proof','audit','verify','all']);ap.add_argument('--replace',action='store_true',help='Replace V2.1 outputs only.');a=ap.parse_args()
    OUT21.mkdir(parents=True,exist_ok=True)
    for step in (['preview','master','share','proof','audit','verify'] if a.action=='all' else [a.action]):
        if step in ('preview','master','share'):{'preview':preview,'master':master,'share':share}[step](a.replace)
        elif step=='proof':proofs()
        else:
            from v21_verify import audit, verify
            (audit if step=='audit' else verify)()


if __name__=='__main__':main()
