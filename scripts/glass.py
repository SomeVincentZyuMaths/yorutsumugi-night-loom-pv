"""OpenGL back end. Logical film gate 1920 x 1080, y down, independent of export size."""
import math
import moderngl as gl
import numpy as np
from PIL import Image
from plates import GENERATORS

FULL = '''#version 330
void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,0,1); }'''

GROUND = '''#version 330
uniform vec2 u_res,u_pole,u_drift;
uniform vec3 u_paper,u_halo,u_ink,u_metal,u_red;
uniform float u_t,u_power,u_light,u_radius;
out vec4 frag;
float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float noise(vec2 p){vec2 i=floor(p);vec2 f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
void main(){
 vec2 st=gl_FragCoord.xy/u_res; vec2 p=st*vec2(1920,1080); vec2 q=(p-u_pole)/vec2(u_radius,u_radius*.99);
 float radius=length(q); float glow=exp(-.48*radius*radius); vec3 col=mix(u_paper,u_halo,.12+glow*.78);
 float fiber=noise(p*vec2(.024,.28)+u_drift*.08)-.5;
 float cloud=noise(p*.003+u_drift*.001)-.5;
 float grain=hash(floor(p*.86))-.5; float grain2=hash(floor(p*.5)+floor(u_t*5.)*vec2(5,11))-.5;
 float paperGrain=(grain*.016+grain2*.0035+fiber*.009+cloud*.019)*(1.+u_light*.22);
 col+=paperGrain; col+=u_metal*(.008*u_power)*glow;
 // A plate-mark and an incomplete blind-embossed halo behind the engraved object.
 float edge=1.-smoothstep(.001,.0055,abs(radius-1.04));
 float arc=edge*(.18+.82*smoothstep(-.38,.5,q.x+.49*q.y)); col=mix(col,u_metal,arc*.34);
 float second=(1.-smoothstep(.0008,.004,abs(radius-1.079)))*smoothstep(.02,.7,-q.y+.4*q.x);col=mix(col,u_metal,second*.19);
 float inner=1.-smoothstep(.972,1.,radius); col=mix(col,u_metal,inner*(.027+.012*q.y));
 vec2 world=p+u_drift;vec2 cell=mod(world+48.,96.)-48.;
 float lattice=(1.-smoothstep(.48,1.65,length(cell)))*(.28+.72*exp(-.36*radius*radius)); col=mix(col,u_metal,lattice*.25);
 float vignette=smoothstep(.35,.76,length((st-.5)*vec2(.93,1.))); col*=1.-vignette*mix(.145,.072,u_light);
 frag=vec4(clamp(col,0.,1.),1.);
}'''

WIRE_V = '''#version 330
in vec3 a0,a1;in vec4 style;in float progress;
uniform vec2 center;uniform float scale,roll,aa,opacity,clock,motion,flare;
uniform vec3 angles,metal,red,gold;
out float side,along;flat out float span,radius;flat out vec4 tint;
vec3 rot(vec3 p){vec3 c=cos(angles),s=sin(angles);p.yz=mat2(c.x,s.x,-s.x,c.x)*p.yz;p.xz=mat2(c.y,-s.y,s.y,c.y)*p.xz;p.xy=mat2(c.z,s.z,-s.z,c.z)*p.xy;return p;}
vec2 project(vec3 p){float k=2.95/(2.95-p.z*.48);vec2 q=p.xy*k;return center+scale*mat2(cos(roll),sin(roll),-sin(roll),cos(roll))*q;}
void main(){
 vec3 p0=rot(a0),p1=rot(a1);vec2 x0=project(p0),x1=project(p1);vec2 d=x1-x0;span=max(length(d),.001);d/=span;vec2 n=vec2(-d.y,d.x);
 float front=smoothstep(-.88,.82,(p0.z+p1.z)*.5);int kind=int(style.x+.1);
 vec3 col=kind==2?red:(kind==3?gold:metal);float alpha=(kind==1? .40: .88)*mix(kind==2?.59:.24,1.,front)*style.z;
 float tracer=pow(max(0.,cos(6.283*(progress*1.7-clock*.14+style.w*.15))),16.)*(.30+.70*front);
 if(kind==0){col=mix(col,gold,tracer*.37);alpha+=.10*tracer;}
 if(kind==2){alpha=mix(.78,1.,front); col=mix(col,gold,tracer*(.26+.32*flare));}
 radius=style.y*.50*clamp(sqrt(scale/285.),.85,1.48)*(1.+(kind==2?.12*motion:0.));
 float s=(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4)?1.:0.;float v=(gl_VertexID==2||gl_VertexID==4||gl_VertexID==5)?1.:-1.;
 float pad=radius+aa; along=mix(-pad,span+pad,s);side=v*pad;vec2 xy=x0+along*d+side*n;
 gl_Position=vec4(xy/vec2(960,540)-1.,0.,1.);tint=vec4(col,clamp(alpha*opacity,0.,1.));
}'''
WIRE_HEAD = '''#version 330
in float side,along;flat in float span,radius;flat in vec4 tint;uniform float aa;out vec4 frag;
float wire_coverage(){float dx=max(max(-along,along-span),0.);float dist=length(vec2(dx,side));return 1.-smoothstep(max(0.,radius-aa*.62),radius+aa*.70,dist);}
'''
WIRE_F = WIRE_HEAD + 'void main(){frag=vec4(tint.rgb,tint.a*wire_coverage());}'

TYPE_V = '''#version 330
in vec4 pose,region,color;in vec2 rotation;out vec2 uv,local;flat out vec2 halfsize;flat out int rule;out vec4 tint;uniform float footprint;
void main(){float x=(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4)?1.:0.;float y=(gl_VertexID==2||gl_VertexID==4||gl_VertexID==5)?1.:0.;vec2 k=vec2(x,y);rule=(region.x<.00045&&region.y<.00045)?1:0;halfsize=.5*pose.zw;vec2 d=(k*2.-1.)*(halfsize+(rule==1?footprint:0.));local=d;vec2 p=pose.xy+mat2(rotation.x,rotation.y,-rotation.y,rotation.x)*d;gl_Position=vec4(p/vec2(960,540)-1.,0,1);uv=mix(region.xy,region.zw,k);tint=color;}'''
TYPE_HEAD = '''#version 330
uniform sampler2D page;in vec2 uv,local;flat in vec2 halfsize;flat in int rule;in vec4 tint;out vec4 frag;
'''
TYPE_BODY='''void main(){float a;if(rule==1){vec2 d=halfsize-abs(local);vec2 fw=max(vec2(.001),fwidth(local));vec2 cov=clamp(d/fw+.5,0.,1.)*min(vec2(1.),halfsize*2./fw);a=cov.x*cov.y;}else{a=glyphInk(uv);}frag=vec4(tint.rgb,tint.a*a);}'''
TYPE_F=TYPE_HEAD+'float glyphInk(vec2 p){return texture(page,p).r;}\n'+TYPE_BODY

PACK = '''#version 330
uniform sampler2D film;uniform int height;out vec4 pixel;
float Y(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 getp(ivec2 p){return texelFetch(film,p,0).rgb;}
vec2 uv(ivec2 p){vec3 c=.25*(getp(p)+getp(p+ivec2(1,0))+getp(p+ivec2(0,1))+getp(p+ivec2(1,1)));return 128./255.+(224./255.)*vec2((c.b-Y(c))/1.8556,(c.r-Y(c))/1.5748);}
void main(){ivec2 q=ivec2(gl_FragCoord.xy);ivec2 p=ivec2(q.x*4,q.y);if(q.y<height){pixel=16./255.+219./255.*vec4(Y(getp(p)),Y(getp(p+ivec2(1,0))),Y(getp(p+ivec2(2,0))),Y(getp(p+ivec2(3,0))));}else{p.y=(q.y-height)*2;pixel=vec4(uv(p),uv(p+ivec2(2,0)));}}'''


def uniforms(program,**kwargs):
    for key,val in kwargs.items(): program[key].value=val


TURN = '''#version 330
uniform sampler2D oldplate,newplate;uniform vec2 res,way;uniform float amount,seed;uniform vec3 silk;out vec4 frag;
void main(){vec2 st=gl_FragCoord.xy/res;vec2 n=way/(abs(way.x)+abs(way.y));float crosspos=dot(st-.5,vec2(-n.y,n.x));
 float w=.5+dot(st-.5,n)+.030*sin(crosspos*7.+seed)+.009*sin(crosspos*18.+seed*.7);
 float d=w-mix(-.12,1.12,amount);float pixel=max(fwidth(w),.0003);
 vec3 col=mix(texture(oldplate,st).rgb,texture(newplate,st).rgb,1.-smoothstep(-pixel,pixel,d));
 float seam=1.-smoothstep(.7*pixel,2.4*pixel,abs(d));
 float companion=1.-smoothstep(0.,1.15*pixel,abs(d-.005));
 col=mix(col,silk,seam*.94+companion*.48); frag=vec4(col,1.);}'''


class Glass:
    def __init__(self,w,h,*,meshes=None,type_fragment=None,wire_fragment=None):
        self.w=w; self.h=h; self.ctx=c=gl.create_standalone_context(require=330)
        self.tex=c.texture((w,h),4); self.tex.filter=(gl.NEAREST,gl.NEAREST); self.frame=c.framebuffer([self.tex]);
        self.raw=c.texture((w//4,h+h//2),4); self.packframe=c.framebuffer([self.raw]);
        self.master=(self.tex,self.frame);self.pages=[]
        for _ in range(2):
            tex=c.texture((w,h),4);tex.filter=(gl.NEAREST,gl.NEAREST);self.pages.append((tex,c.framebuffer([tex])))
        self.turn=c.program(vertex_shader=FULL,fragment_shader=TURN);self.turnv=c.vertex_array(self.turn,[]);uniforms(self.turn,oldplate=0,newplate=1,res=(w,h))
        self.bg=c.program(vertex_shader=FULL,fragment_shader=GROUND); self.bgv=c.vertex_array(self.bg,[])
        self.packer=c.program(vertex_shader=FULL,fragment_shader=PACK); self.packv=c.vertex_array(self.packer,[])
        self.wire=c.program(vertex_shader=WIRE_V,fragment_shader=WIRE_F if wire_fragment is None else wire_fragment); self.mesh={}; self.buffers=[]
        for name,maker in GENERATORS.items():
            if meshes is not None and name not in meshes:continue
            data=maker(); buf=c.buffer(data); self.buffers.append(buf); self.mesh[name]=(c.vertex_array(self.wire,[(buf,'3f 3f 4f 1f /i','a0','a1','style','progress')]),len(data))
        self.type=c.program(vertex_shader=TYPE_V,fragment_shader=TYPE_F if type_fragment is None else type_fragment); self.tb=c.buffer(reserve=14*4*10000,dynamic=True)
        self.tv=c.vertex_array(self.type,[(self.tb,'4f 4f 4f 2f /i','pose','region','color','rotation')]); c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        uniforms(self.packer,film=0,height=h); uniforms(self.type,page=0,footprint=1920/w)

    def ground(self,t,pal,pole,radius,drift,power):
        self.frame.use(); self.ctx.disable(gl.BLEND); prog=self.bg
        uniforms(prog,u_res=(self.w,self.h),u_pole=pole,u_radius=radius,u_drift=drift,u_paper=pal[0],u_halo=pal[1],u_metal=pal[5],u_power=power,u_t=t,u_light=1. if sum(pal[0])>1.45 else 0.)
        self.bgv.render(vertices=3);self.ctx.enable(gl.BLEND)

    def target(self,i=None):self.tex,self.frame=self.master if i is None else self.pages[i]

    def page_turn(self,k,way,j):
        self.target();self.frame.use();self.ctx.disable(gl.BLEND);self.pages[0][0].use(0);self.pages[1][0].use(1)
        uniforms(self.turn,amount=k,way=way,seed=j*.73,silk=(.88,.37,.26));self.turnv.render(vertices=3)

    def sculpture(self,key,center,scale,angles,roll,opacity,t,pal,beat,attack):
        uniforms(self.wire,center=center,scale=scale,angles=angles,roll=roll,opacity=opacity,clock=t,motion=beat,flare=attack,aa=1920/self.w,metal=pal[5],red=pal[3],gold=pal[6]); v,n=self.mesh[key];v.render(gl.TRIANGLES,vertices=6,instances=n)

    def text(self,records,atlas):
        if records:
            data=np.asarray(records,dtype='f4');self.tb.write(data);atlas.use(0);self.tv.render(gl.TRIANGLES,vertices=6,instances=len(data))

    def still(self): return Image.frombytes('RGB',(self.w,self.h),self.frame.read(components=3,alignment=1))

    def nv12(self,pbo):
        self.packframe.use();self.ctx.disable(gl.BLEND);self.tex.use(0);self.packv.render(vertices=3);self.packframe.read_into(pbo,components=4,alignment=1)
