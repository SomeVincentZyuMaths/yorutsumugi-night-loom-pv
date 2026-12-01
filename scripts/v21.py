"""V2.1: same eleven engraved plates, camera and score as V2. Only the printing changes."""
import os
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import ImageFont

from direction import END, SHOTS, STARTS, shot_at
from film import Film
from glass import FULL, TYPE_V, TYPE_HEAD, TYPE_BODY, WIRE_HEAD, Glass, uniforms
from project import ROOT
from typecase import Typecase, find_font, tint

EDITION = '02.1-英文标注与避让'
OUT21 = ROOT/'output'/EDITION
STUDY21 = ROOT/'temp'/EDITION
WORK21 = STUDY21/'.runtime'
NAMES = {'spindle':'Silk Spindle', 'loom':'Woven Silk', 'moon':'Ringed Moon',
         'flower':'Layered Petals', 'ribbon':'Twisted Ribbon', 'wave':'Sound Ripples',
         'knot':'Trefoil Knot', 'eye':'Needle’s Eye', 'aster':'Open Blossom'}
_bounds=tuple(round(t*1000) for t in (*STARTS,END))
PLATE_SPANS=tuple(zip(_bounds,_bounds[1:]))


def owner(q):
    """Assign one plate to the entire sung interval. A tie preserves V2's onset choice."""
    lo,hi=round(q.start*1000),round(q.end*1000);old=shot_at(q.start)
    return max(range(len(SHOTS)),key=lambda j:
               (max(0,min(hi,PLATE_SPANS[j][1])-max(lo,PLATE_SPANS[j][0])),j==old))


class PrintType(Typecase):
    # Design-space pixels at 1080p. The clock alone keeps its fixed digit cells.
    styles={'masthead':('title21',29.,1.1), 'micro':('label21',17.5,.8),
            'figure':('label21',20.,.55), 'cue':('label21',21.5,1.),
            'credit':('label21',20.,.85), 'folio':('label21',18.5,.85),
            'chapter':('label21',20.,.8)}

    def __init__(self,ctx):
        super().__init__(ctx)
        win=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
        for key,env,file in [('title21','YORU_TITLE_FONT','pala.ttf'),('label21','YORU_LABEL_FONT','corbel.ttf')]:
            self.base[key]=100; self.font[key]=ImageFont.truetype(find_font(env,win/file),100)

    def label(self,role,txt,x,y,sz,col,track=0.,align='left'):
        face,size,tracking=self.styles[role]
        self.text(' '.join(txt.split()),x,y,size,col,face,tracking,align)

    def atlas_region(self,face,uv):
        # Mark only the new Latin faces. Do not change V2's Japanese/Chinese/italic sampling.
        u,v,s,t=uv
        return (u+2,v,s+2,t) if face in ('title21','label21') else uv


# This is NOT a subtitle box. Render the exact animated glyph atlas coverage, excluding
# rules and decoration. In the separate wire pass only, lift the ink for a few pixels
# near those strokes. Paper, thread, palette and sculpture geometry remain untouched.
PRINT_INK='''float glyphInk(vec2 p){
    if(p.x<1.5)return texture(page,p).r;
    vec2 u=p-vec2(2.,0.),dx=dFdx(p),dy=dFdy(p);float v=0.;
    for(int x=0;x<4;x++)for(int y=0;y<4;y++)
        v+=texture(page,u+((float(x)-1.5)*dx+(float(y)-1.5)*dy)*.25).r;
    return v/16.;}
'''
GLYPH_MASK=TYPE_HEAD+PRINT_INK+'''
void main(){if(rule==1)discard;
    // A one-pixel SC serif can lie between half-resolution texel centers. Include
    // all four corresponding full-resolution sample locations, not just the center.
    vec2 dx=.25*dFdx(uv),dy=.25*dFdy(uv);
    float cover=max(glyphInk(uv),max(max(glyphInk(uv-dx-dy),glyphInk(uv+dx-dy)),
                                    max(glyphInk(uv-dx+dy),glyphInk(uv+dx+dy))));
    float glyph=smoothstep(.045,.50,cover);
    frag=vec4(1.,1.,1.,glyph*smoothstep(.025,.33,tint.a));}'''

DILATE='''#version 330
uniform sampler2D src; uniform ivec2 axis; out float ink;
void main(){ivec2 p=ivec2(gl_FragCoord.xy), hi=textureSize(src,0)-1; float m=0.;
    for(int i=-4;i<=4;i++){int d=abs(i); float w=d<=2?1.:(d==3?.72:.26);
        m=max(m,w*texelFetch(src,clamp(p+i*axis,ivec2(0),hi),0).r);} ink=m;}'''

GUARDED_WIRE=WIRE_HEAD+'''
uniform sampler2D inkMap; uniform vec2 viewSize; uniform bool hasInk, diagnostic;
void main(){float raw=tint.a*wire_coverage();
    float hold=hasInk?texture(inkMap,gl_FragCoord.xy/viewSize).r:0.;
    float finalAlpha=raw*(1.-smoothstep(.04,.82,hold));
    frag=diagnostic?vec4(raw,finalAlpha,0.,1.):vec4(tint.rgb,finalAlpha);}
'''


class PrintGlass(Glass):
    mask_size=(960,540)  # same physical clearance for 1080p, 720p and audits

    def __init__(self,w,h):
        super().__init__(w,h,wire_fragment=GUARDED_WIRE,type_fragment=TYPE_HEAD+PRINT_INK+TYPE_BODY)
        c=self.ctx
        self.mask_program=c.program(vertex_shader=TYPE_V,fragment_shader=GLYPH_MASK)
        self.mask_vao=c.vertex_array(self.mask_program,[(self.tb,'4f 4f 4f 2f /i','pose','region','color','rotation')]);uniforms(self.mask_program,page=0,footprint=2.)
        self.spread=c.program(vertex_shader=FULL,fragment_shader=DILATE);self.spread_vao=c.vertex_array(self.spread,[]);uniforms(self.spread,src=0)
        self.inks=[c.texture(self.mask_size,1) for _ in range(3)]
        for tex in self.inks:tex.filter=(gl.LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=False
        self.ink_frames=[c.framebuffer([tex]) for tex in self.inks]
        uniforms(self.wire,inkMap=1,viewSize=(w,h),hasInk=False,diagnostic=False)

    def reserve(self,records,atlas):
        self.wire['hasInk'].value=bool(records)
        if not records:return
        self.ink_frames[0].use();self.ink_frames[0].clear()
        self.ctx.enable(gl.BLEND);self.tb.write(np.asarray(records,dtype='f4'));atlas.use(0)
        self.mask_vao.render(gl.TRIANGLES,vertices=6,instances=len(records))
        self.ctx.disable(gl.BLEND)
        for i,axis in enumerate(((1,0),(0,1))):
            self.ink_frames[i+1].use();self.inks[i].use(0);self.spread['axis'].value=axis;self.spread_vao.render(vertices=3)
        self.inks[2].use(1);self.frame.use();self.ctx.enable(gl.BLEND)


class Film21(Film):
    glass_type=PrintGlass
    typecase_type=PrintType

    def __init__(self,w=1920,h=1080):
        super().__init__(w,h,work=WORK21)
        self.owners=tuple(owner(q) for q in self.score.cues)

    def caption_shot(self,q):return self.owners[q.idx]

    def prepare_type(self,q,t,cam,a,stage,beat):
        c=self.c;c.begin()
        if q:self.caption(q,t,cam,a)
        caption=c.records.copy();c.begin();self.framework(t,cam,stage,beat);folio=c.records.copy()
        self.g.reserve(caption+folio,c.tex)
        return caption,folio

    def folio_name(self,j,p):
        super().folio_name(j,p);c=self.c
        face,size,track=c.styles['chapter'];x=239+c.length(SHOTS[j].name.upper(),size,face,track)
        c.text('·',x+12,991,22,tint(p[3],.93),face)
        c.text(NAMES[SHOTS[j].mesh],x+32,992,23,tint(p[2],.98),face,.35)
