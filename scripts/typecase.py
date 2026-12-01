"""Batched, high-resolution glyphs. Position is always a baseline, never a magic text-box offset."""
from dataclasses import dataclass
from functools import lru_cache
import math
import os
from pathlib import Path
import moderngl as gl
from PIL import Image,ImageDraw,ImageFont
from project import ROOT


@dataclass(frozen=True)
class View:
    x:float=960.; y:float=540.; scale:float=1.; angle:float=0.
    def at(self,x,y):
        x=(x-960)*self.scale;y=(y-540)*self.scale;c=math.cos(self.angle);s=math.sin(self.angle)
        return self.x+x*c-y*s,self.y+x*s+y*c


IDENTITY=View()
def tint(rgb,a=1.): return (*rgb,float(a))


def find_font(env,*options):
    for p in [os.environ.get(env)]+list(options):
        if p and Path(p).is_file():return str(p)
    raise RuntimeError('Set '+env+' to the path of an installed matching font.')


class Typecase:
    N=4096
    def __init__(self,ctx):
        w=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
        jp=str(ROOT/'assets/fonts/NightLoomMincho.ttf')
        cn=find_font('YORU_CN_FONT',ROOT/'assets/fonts/NightLoomSongSC.ttf',w/'NotoSerifSC-VF.ttf','/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc')
        mono=find_font('YORU_MONO_FONT',w/'consola.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
        it=find_font('YORU_ITALIC_FONT',w/'georgiai.ttf','/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf')
        serif=find_font('YORU_ROMAN_FONT',w/'georgia.ttf','/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf')
        self.font={};self.base={}
        for key,path,pixels,weight in [('jp',jp,200,565),('display',jp,214,680),('fine',jp,210,345),('cn',cn,112,None),('mono',mono,64,None),('italic',it,110,None),('roman',serif,112,None)]:
            f=ImageFont.truetype(path,pixels);self.font[key]=f;self.base[key]=pixels
            if weight:f.set_variation_by_axes([weight])
        self.tex=ctx.texture((self.N,self.N),1);self.tex.filter=(gl.LINEAR,gl.LINEAR);self.tex.repeat_x=False;self.tex.repeat_y=False
        self.tex.write(bytes([255])*16,viewport=(0,0,4,4),alignment=1);self.white=(1.5/self.N,1.5/self.N,2.5/self.N,2.5/self.N)
        self.x=8;self.y=2;self.shelf=0;self.memo={};self.records=[];self.view=IDENTITY

    def metric(self,face,ch):
        key=(face,ch);m=self.memo.get(key)
        if m is not None:return m
        f=self.font[face];adv=f.getlength(ch);l,t,r,b=f.getbbox(ch,anchor='ls'); w=r-l+4;h=b-t+4
        if ch.isspace() or w<=4 or h<=4:m=(adv,l,t,0,0,self.white)
        else:
            if self.x+w+1>=self.N:self.x=2;self.y+=self.shelf+2;self.shelf=0
            if self.y+h>=self.N:raise MemoryError('Glyph atlas overflow')
            im=Image.new('L',(w,h));ImageDraw.Draw(im).text((2-l,2-t),ch,font=f,anchor='ls',fill=255)
            x,y=self.x,self.y;self.tex.write(im.tobytes(),viewport=(x,y,w,h),alignment=1)
            uv=(x/self.N,y/self.N,(x+w)/self.N,(y+h)/self.N);m=(adv,l-2,t-2,w,h,self.atlas_region(face,uv))
            self.x+=w+2;self.shelf=max(self.shelf,h)
        self.memo[key]=m;return m

    def atlas_region(self,face,uv):return uv

    def begin(self):self.records.clear();self.view=IDENTITY

    def quad(self,x,y,w,h,uv,col,angle=0.):
        if col[3]<=.002 or w<=0 or h<=0:return
        v=self.view; xx,yy=v.at(x,y); w*=v.scale;h*=v.scale
        if xx+max(w,h)<0 or xx-max(w,h)>1920 or yy+max(w,h)<0 or yy-max(w,h)>1080:return
        a=angle+v.angle;self.records.append((xx,yy,w,h,*uv,*col,math.cos(a),math.sin(a)))

    def length(self,txt,sz,face='mono',track=0):
        k=sz/self.base[face];return sum(self.metric(face,c)[0]*k for c in txt)+max(0,len(txt)-1)*track

    def glyph(self,ch,x,y,sz,col,face='jp',angle=0.):
        adv,l,t,w,h,uv=self.metric(face,ch);k=sz/self.base[face]
        if w:
            dx=(l+w*.5)*k;dy=(t+h*.5)*k;c=math.cos(angle);s=math.sin(angle)
            self.quad(x+c*dx-s*dy,y+s*dx+c*dy,w*k,h*k,uv,col,angle)
        return adv*k

    def text(self,txt,x,y,sz,col,face='mono',track=0.,align='left',angle=0.):
        distance=-(self.length(txt,sz,face,track))*({'left':0.,'center':.5,'right':1.}[align]);c=math.cos(angle);s=math.sin(angle)
        for ch in txt:
            adv=self.glyph(ch,x+distance*c,y+distance*s,sz,col,face,angle);distance+=adv+track

    def label(self,role,txt,x,y,sz,col,track=0.,align='left'):
        # The original edition's instrument lettering; later editions can style by role.
        self.text(txt,x,y,sz,col,'mono',track,align)

    def line(self,x,y,xx,yy,width,col):
        self.quad((x+xx)/2,(y+yy)/2,math.hypot(xx-x,yy-y),width,self.white,col,math.atan2(yy-y,xx-x))

    def box(self,x,y,w,h,col):self.quad(x+w/2,y+h/2,w,h,self.white,col)

    def disc(self,x,y,r,col,n=12):
        # Tiny register points, drawn as nested horizontal chords (used sparingly).
        step=2*r/n
        for j in range(n):
            yy=-r+(j+.5)*step; hw=math.sqrt(max(0.,r*r-yy*yy));self.box(x-hw,y+yy-step/2,2*hw,step+.13,col)
