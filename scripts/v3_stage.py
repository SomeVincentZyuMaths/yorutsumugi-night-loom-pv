"""Film a moonlit lake with separate pools of distance, camera travel and borrowed engraved petals."""
from math import sin, cos, pi
import moderngl as gl
import numpy as np
from PIL import Image
from glass import Glass,FULL,uniforms
from project import ROOT
from v3_art import prepare,bank_height

def smooth(x):
    k=max(0.,min(1.,x));return k*k*(3-2*k)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def lerp(a,b,t):return a+(b-a)*t

SPRITE_V='''#version 330
uniform vec4 box;uniform vec2 pivot,rot;out vec2 uv;out float sy;
void main(){float u=(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4)?1.:0.;float v=(gl_VertexID==2||gl_VertexID==4||gl_VertexID==5)?1.:0.;uv=vec2(u,v);
vec2 q=(uv-pivot)*box.zw;q=mat2(rot.x,rot.y,-rot.y,rot.x)*q+box.xy;sy=q.y;gl_Position=vec4(q/vec2(960.,540.)-1.,0.,1.);}'''
SPRITE_F='''#version 330
uniform sampler2D plate;uniform vec3 dye;uniform vec4 veil;uniform vec2 sway,pivot;uniform float opacity,mirror,star,phase;
in vec2 uv;in float sy;out vec4 color;
void main(){vec2 k=uv;k.x+=sway.x*(pow(1.-k.y,2.)-pow(1.-pivot.y,2.))*(.77+.23*sin(phase+uv.x*4.+uv.y*2.));k.y+=sway.y*sin(uv.x*5.+phase)*sin(uv.y*3.14159);if(mirror>.5)k.x=1.-k.x;
if(any(lessThan(k,vec2(0.)))||any(greaterThan(k,vec2(1.))))discard;vec4 src=texture(plate,k);if(src.a<.004)discard;
vec3 c=mix(src.rgb/max(.001,src.a)*dye,veil.rgb,veil.a);float a=src.a*opacity;if(star>.5)a*=1.-smoothstep(370.,505.,sy);
color=vec4(c,a);}'''

class Stage:
    def __init__(self,w,h):
        shade=ROOT/'assets'/'nightbook'
        self.g=Glass(w,h,meshes=(),type_fragment=(shade/'ink.glsl').read_text(encoding='utf8'));self.ctx=c=self.g.ctx;self.w=w;self.h=h;self.bank=bank_height(True)
        def full(name):
            p=c.program(vertex_shader=FULL,fragment_shader=(shade/(name+'.glsl')).read_text(encoding='utf8'));return p,c.vertex_array(p,[])
        self.sky,self.skyv=full('sky');self.effect,self.ev=full('scene');self.printer,self.pv=full('print');self.sp=c.program(vertex_shader=SPRITE_V,fragment_shader=SPRITE_F);self.sv=c.vertex_array(self.sp,[])
        for p in (self.sky,self.effect,self.printer):p['res'].value=(w,h)
        uniforms(self.printer,backing=0,inlay=1);self.sp['plate'].value=0
        def layer():
            tex=c.texture((w,h),4);tex.filter=(gl.NEAREST,gl.NEAREST);return tex,c.framebuffer([tex])
        self.base,self.basef=layer();self.fg,self.fgf=layer();self.stats=c.texture((w,h),4);self.printframe=c.framebuffer([self.g.tex,self.stats]);self.plates={}
        for name,path in prepare().items():
            with Image.open(path) as im:a=np.array(im.convert('RGBA'))
            a[:,:,:3]=((a[:,:,:3].astype('u2')*a[:,:,3:4].astype('u2')+127)//255).astype('u1')
            hh,ww=a.shape[:2];tex=c.texture((ww,hh),4,a.tobytes());tex.repeat_x=tex.repeat_y=False;tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);key=name.split('-',1)[1];dims={'starflower':(800,1040),'first-bloom':(900,1080),'full-bloom':(900,1080)}.get(key,(ww,hh));self.plates[key]=(tex,*dims)

    def sprite(self,key,x,y,scale=1.,*,angle=0.,pivot=(0.,0.),alpha=1.,tint=(1.,1.,1.),fog=(0.,0.,0.,0.),wind=(0.,0.),flip=False,star=False):
        if alpha<=.002:return
        tex,w,h=self.plates[key];sx,sy=scale if isinstance(scale,tuple) else (scale,scale);tex.use(0)
        uniforms(self.sp,box=(float(x),float(y),w*sx,h*sy),rot=(cos(angle),sin(angle)),pivot=pivot,opacity=alpha,dye=tint,veil=fog,sway=wind,mirror=float(flip),star=float(star),phase=self.clock*.77);self.sv.render(gl.TRIANGLES,vertices=6)

    def flower(self,key,at,sc,*,angle=0.,flip=False,alpha=1.,tint=(1.,1.,1.),fog=(0.,0.,0.,0.)):
        px,py=(347/800,281/1040) if key=='starflower' else (448/900,314/1080);pv=(1-px if flip else px,py)
        self.sprite(key,*at,sc,pivot=pv,angle=angle,alpha=alpha,tint=tint,flip=flip,fog=fog,wind=(.011*sin(self.clock*1.12+at[0]*.014),.0013))

    def paint(self,t,boxes):
        self.clock=t;g=self.g;c=self.ctx;night=t>85 and t<110;first=t<85;last=not(night or first)
        # Small deliberate story beats: far world drifts, close world crosses frame. Not a per-beat global zoom.
        if night:
            glide=ramp(t,93.1,104.1);lift=ramp(t,102.65,106.38);dawn=.035;dx=-168*glide;dy=125*lift
            hx=1540-161*glide+6*sin((t-94.5)*.54);hy=463+165*lift+5*cos(t*.52);size=1.04+.105*glide-.12*lift
            reveal=ramp(t,103.88,105.65);breath=ramp(t,99.58,100.32)*(1.-ramp(t,101.0,104.8));spark=.14+.83*breath-.08*lift;moon=(1507+dx*.052,209+dy*.18)
        elif first:
            glide=ramp(t,51.2,60.);lift=0.;dawn=.09;dx=-64*glide;dy=-11*glide;hx=1483-35*glide;hy=485-14*glide;size=.92+.12*glide
            reveal=.86;moon=(1677.,204.);spark=.21
        else:
            glide=ramp(t,152.50,160.13);lift=ramp(t,156.23,160.25);dawn=.39+.59*ramp(t,152.58,160.32)
            dx=103*glide;dy=-43*glide;hx=lerp(1946,1446,glide);hy=lerp(422,480,glide);size=lerp(2.58,.82,glide)
            reveal=0.;moon=(1616.,190.);spark=.19+.38*ramp(t,158.9,160.18)
        key='night' if not last else 'dawn';self.scene={'heart':(hx,hy),'moon':moon,'light':spark,'reveal':reveal,'near_travel':dx,'far_travel':dx*.16,'scale':size,'dawn':dawn}
        c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
        self.basef.use();c.disable(gl.BLEND);uniforms(self.sky,travel=(dx,dy),dawn=dawn,clock=t);self.skyv.render(vertices=3);c.enable(gl.BLEND)
        local=t-(94.5 if night else 152.5 if last else 51.45)
        self.sprite('cloud',-288+dx*.09+2.7*local,77+dy*.20,(1.07,.68),alpha=.65,tint=(.79,.85,1.09))
        self.sprite('cloud',995+dx*.11-2.1*local,97+dy*.19,(.88,.73),alpha=.72 if not last else .93,tint=(1.08,1.,1.04))
        self.sprite('cloud',648+dx*.16,258+dy*.24,(1.13,.49),alpha=.35 if not last else .64,tint=(1.05,.96,1.04))
        self.sprite('ridge-'+key,-192+dx*.16,dy*.27,(1.,1.),alpha=1.)
        self.sprite('lake-'+key,-192+dx*.30,dy*.38,(1.,1.))
        self.sprite('bank-'+key,-192+dx*.49,dy*.59,(1.,1.08),tint=(.96,.98,1.03))
        self.fgf.use();self.fgf.clear(0,0,0,0);c.enable(gl.BLEND)
        self.sprite('stars',-192+dx*.035,dy*.12,.998,alpha=.84*(1-dawn*.84),star=True)
        uniforms(self.effect,moon=moon,heart=(hx,hy),spark=spark,reveal=reveal,kind=0.,clock=t)
        if reveal>0:self.ev.render(vertices=3)
        if night and reveal>.02:
            self.sprite('cloud',moon[0]-570+100*lift,moon[1]-85,(.81,.48),alpha=.52*(1.-.50*reveal),tint=(.78,.85,.99))
        if last:
            # The lens first crops a single petal at the film edge. These are rooted in world space,
            # so pulling back uncovers an actual slope instead of duplicating flowers on a fixed grid.
            z=size/.82
            for x,depth,sz,ang,flip in [(1817,30,.32,-.20,True),(1741,79,.25,.17,False),(1672,45,.14,-.28,True),(1320,26,.23,.13,False),(1197,11,.12,-.27,True),(1592,35,.095,.09,False),(1896,60,.16,.14,True),(1361,23,.085,.13,True)]:
                xx=hx+(x-1446)*z;sc=sz*z;rot=ang+.035*sin(t*.6+x);rx=146*(-1 if flip else 1);ry=766;rootx=xx+sc*(rx*cos(rot)-ry*sin(rot));idx=int(np.clip(rootx+192-dx*.49,0,len(self.bank)-1));yy=dy*.59+self.bank[idx]*1.08+depth-sc*(rx*sin(rot)+ry*cos(rot));fog=(.28,.30,.36,.16+(.35-sz)*.70)
                self.flower('first-bloom' if flip else 'full-bloom',(xx,yy),sc,angle=rot,flip=flip,tint=(.93,.92,.98),fog=fog)
        elif night:
            self.flower('starflower',(1790+dx*.37,684+dy*.42),.39,angle=-.18,flip=True,tint=(.59,.72,.85),fog=(.27,.34,.44,.36))
        artist='starflower' if night else ('first-bloom' if first else 'full-bloom')
        tone=(.81+.16*spark-.20*reveal,.84+.10*spark-.14*reveal,.97-.10*reveal) if night else ((.87,.88,1.0) if first else (1.08,.99,.96))
        self.flower(artist,(hx,hy),size,angle=(.032*sin(t*.51)-.065 if night else -.14+.12*glide+.022*sin(t*.47)),tint=tone)
        self.effect['kind'].value=1.;self.ev.render(vertices=3)
        self.sprite('foreground',-192+dx*.96,dy*.89,(1.,1.015),angle=0.,tint=(.83,.88,.96),wind=(.007*sin(t*.70),.0015))
        self.printframe.use();c.disable(gl.BLEND);self.base.use(0);self.fg.use(1);self.printer['guards'].write(np.asarray(boxes,dtype='f4').tobytes());self.printer['dawn'].value=dawn;self.pv.render(vertices=3)
        # Never draw type into the diagnostic attachment.
        g.target();g.frame.use();c.enable(gl.BLEND)
