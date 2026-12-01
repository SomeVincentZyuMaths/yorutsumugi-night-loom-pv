"""V3 proof edition, not a whole-film renderer. Times are absolute in the original single."""
from bisect import bisect_right
import argparse,json,math
from pathlib import Path
import numpy as np
from project import ROOT
from score import cues
from romaji import load as readings
from typecase import Typecase,tint
from render import encode
from v3_art import STUDY,TEST,AUDIT,DELIVERY
from v3_stage import Stage,ramp

CUTS={'breath':(94.5,106.5,'01 - 星花与月牙 · 12秒.mp4'),'bloom':(152.5,160.5,'02 - 夜坡盛放 · 8秒.mp4')}
LAYOUT={i:(146.,44. if i%3 else 65.) for i in (5,6,7,8,9,12,13,14,15,16,25,26,27,28)}
VOID=(9500.,9500.,9500.,9500.)
IVORY=(1.,.937,.833);PEACH=(1.,.685,.505);SOFT=(.909,.866,.800);GOLD=(.888,.711,.499)
def blend(a,b,f):return tuple(x+(y-x)*f for x,y in zip(a,b))
def luminance(col):
    a=np.array(col,dtype=float);b=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);return float(b @ [.2126,.7152,.0722])

class NightFilm:
    def __init__(self,w=1280,h=720):
        self.stage=Stage(w,h);self.g=self.stage.g;self.c=Typecase(self.g.ctx);self.lines=cues();self.ro=readings();self.starts=[q.start for q in self.lines];self.audit=None

    def caption(self,t):
        c=self.c;c.begin();self.groups=[];self.lumas={};self.qnum=None;self.rosz=None
        def group(name,draw):
            idx=len(c.records);draw();rec=c.records[idx:]
            if rec:
                r=np.array(rec);dx=(abs(r[:,12])*r[:,2]+abs(r[:,13])*r[:,3])*.5;dy=(abs(r[:,13])*r[:,2]+abs(r[:,12])*r[:,3])*.5;rect=(min(r[:,0]-dx),min(r[:,1]-dy),max(r[:,0]+dx),max(r[:,1]+dy))
                if name in ('roman','zh'):self.lumas[name]=min(luminance(k[8:11]) for k in rec)
            else:rect=VOID
            self.groups.append((name,rect))
        i=bisect_right(self.starts,t)-1;q=self.lines[i] if i>=0 and t<self.lines[i].end+.23 else None
        if q is not None:
            self.qnum=q.idx+1;x,indent=LAYOUT[self.qnum];tokens=q.glyphs;n=len(tokens);chunks=[list(range(n))] if q.split==0 else [list(range(q.split)),list(range(q.split,n))]
            for seq in chunks:
                while seq and tokens[seq[0]][0].isspace():seq.pop(0)
                while seq and tokens[seq[-1]][0].isspace():seq.pop()
            jpface='display' if len(chunks)==1 else 'jp';wid=max(c.length(''.join(tokens[k][0] for k in part),100,jpface,-1.5) for part in chunks)/100;sz=min(149 if len(chunks)==1 else 113,801/max(.01,wid))
            low=532 if len(chunks)==1 else 452+(sz*1.15+13);robase=low+91;age=t-q.start
            for j in (0,1):
                def row():
                    if j>=len(chunks):return
                    xx=x+j*indent;yy=low if j==1 or len(chunks)==1 else 452
                    for k in chunks[j]:
                        ch,st,d=tokens[k];ent=ramp(age+.04,0,.19+k*.004);hot=(1.-ramp(t,st+d*.79,st+d+.11)) if t>=st else 0.
                        color=blend(IVORY if t>=st else SOFT,PEACH,hot);adv=c.glyph(ch,xx-7*(1-ent),yy+12*(1-ent)-hot*.9,sz,tint(color),jpface);xx+=adv-1.45
                group('ja'+str(j+1),row)
            def roman():
                ws=self.ro[q.idx]['words'];space=11.;track=.23;chars=sum(max(0,len(w['roman'])-1) for w in ws);advance=sum(c.length(w['roman'],1,'italic') for w in ws)
                size=min(39.,(825.-space*(len(ws)-1)-chars*track)/advance);self.rosz=size;xx=x+4
                for w in ws:
                    hot=ramp(t,w['start']-.023,w['start']+.064)*(1-ramp(t,w['end'],w['end']+.09));color=blend((.945,.858,.737),PEACH,hot);c.text(w['roman'],xx,robase,size,tint(color),'italic',track);xx+=c.length(w['roman'],size,'italic',track)+space
            group('roman',roman)
            def translation():
                size=min(43.,(1210-1.25*(len(q.zh)-1))/max(.01,c.length(q.zh,1,'cn')));c.text(q.zh,960,898,size,tint(IVORY),'cn',1.25,'center')
            group('zh',translation)
        else:self.groups=[(n,VOID) for n in ('ja1','ja2','roman','zh')]
        def title():
            c.text('よるつむぎ',106,107,32,tint(IVORY,.92),'jp',1.15);ww=c.length('よるつむぎ',32,'jp',1.15);xx=106+ww+24;c.line(xx,87,xx,107,1.3,tint(GOLD,.80));c.text('MIMI',xx+19,105,23,tint(IVORY,.83),'roman',.8);c.text('初音ミク',xx+100,105,21,tint(IVORY,.83),'jp',.7)
        group('title',title)
        return [r for _,r in self.groups]

    def draw(self,t):
        boxes=self.caption(t);self.stage.paint(t,boxes);self.g.text(self.c.records,self.c.tex)
        if self.audit is not None:self.audit.inspect(self,t)

class GateAudit:
    """Read the real GPU print's independent foreground coverage and pre-type luminance at every frame."""
    def __init__(self):
        self.total=self.cross=0;self.minimum={'roman':100.,'zh':100.};self.rosz=100.;self.maxguard=0;self.maxraw=0;self.minspace=999.;self.landmarks={}
    def inspect(self,f,t):
        w,h=f.g.w,f.g.h;a=np.frombuffer(f.stage.stats.read(alignment=1),np.uint8).reshape(h,w,4);self.total+=1
        if 101.230<=t<103.910:self.cross+=1;assert f.qnum==14
        def pixel_box(r,pad):
            x0,y0,x1,y1=r;return (slice(max(0,math.ceil((y0-pad)*h/1080-.5)),min(h,math.floor((y1+pad)*h/1080-.5)+1)),slice(max(0,math.ceil((x0-pad)*w/1920-.5)),min(w,math.floor((x1+pad)*w/1920-.5)+1)))
        last=None
        for name,r in f.groups:
            if r==VOID:continue
            x0,y0,x1,y1=r;assert 45<x0<x1<1875 and 45<y0<y1<1000,(t,name,r)
            region=a[pixel_box(r,24)];over=int(region[:,:,0].max());self.maxguard=max(self.maxguard,over);self.maxraw=max(self.maxraw,int(region[:,:,1].max()));assert over==0,('front matter inside 24px',t,name,over)
            if name.startswith('ja') or name=='roman':assert x1<1040,(t,name,x1)
            if name!='title':
                if last is not None and min(x1,last[2])>max(x0,last[0]):
                    gap=y0-last[3];self.minspace=min(self.minspace,gap);assert gap>15,(t,name,gap)
                last=r
            if name in f.lumas:
                # Conservative: compare the darkest actual ink in the run to the brightest backing pixel anywhere in its bounds.
                bg=int(a[pixel_box(r,0)][:,:,3].max())/255.;v=(f.lumas[name]+.05)/(bg+.05);self.minimum[name]=min(self.minimum[name],v);assert v>=4.5,(t,name,'contrast',round(v,3))
        if f.rosz is not None:self.rosz=min(self.rosz,f.rosz*h/1080)
        if self.total%30==1:self.landmarks[round(t,4)]={k:[round(z,2) for z in v] if isinstance(v,tuple) else round(v,4) for k,v in f.stage.scene.items()}
    def report(self):return {'all_rendered_frames_checked':self.total,'screenshot_line_frames_checked':self.cross,'guard_logical_px':24,'max_foreground_alpha_in_guard_u8':self.maxguard,'max_raw_light_delta_in_guard_u8_before_feather':self.maxraw,'min_roman_and_zh_contrast':{k:round(v,2) for k,v in self.minimum.items()},'min_roman_font_px_at_720p':round(self.rosz,2),'min_text_vertical_gap_logical_px':round(self.minspace,2),'camera_and_light_every_half_second':self.landmarks}

def preset(name,replace):
    low,high,file=CUTS[name];AUDIT.mkdir(parents=True,exist_ok=True);film=NightFilm();film.audit=GateAudit();s=high-low
    chapter=f';FFMETADATA1\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=0\nEND={round(s*1000)}\ntitle=月夜绘本 · '+('星花与月牙' if name=='breath' else '夜坡盛放')+'\n'
    encode(film,low,high,60,DELIVERY/file,'auto',replace,work=STUDY/'.runtime',chapter_text=chapter,title='よるつむぎ · '+Path(file).stem)
    report=film.audit.report();assert report['all_rendered_frames_checked']==round(s*60) and report['screenshot_line_frames_checked']==(161 if name=='breath' else 0)
    (AUDIT/(name+'-print.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(name,report['all_rendered_frames_checked'],'frames;',report['min_roman_and_zh_contrast'],flush=True)

def stills():
    f=NightFilm();TEST.mkdir(parents=True,exist_ok=True)
    for t in (53.5,94.5,99.8,101.6,104.9,106.25,152.75,156.8,159.8):
        f.draw(t);f.g.still().save(TEST/(f'{t:07.3f}.png'))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('action',choices=['stills','breath','bloom']);a.add_argument('--replace',action='store_true');args=a.parse_args()
    if args.action=='stills':stills()
    else:preset(args.action,args.replace)
