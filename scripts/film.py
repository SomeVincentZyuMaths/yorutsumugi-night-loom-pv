"""Art direction: NIGHT LOOM / 夜纺. Composited in print order, then filmed through the moving camera."""
from bisect import bisect_right
from math import sin,cos,pi,atan2,hypot
from direction import SHOTS,STARTS,END,Camera,shot_at,path_point,blend,clamp,ease,mix
from typecase import Typecase,IDENTITY,tint
from score import Score
from project import WORK
from glass import Glass
from romaji import load as load_readings


def stamp(c,x,y,col,scale=1.):
    # Printer's mark: two interlaced shed loops, crossed by a shuttle.
    for points in [[(-17,0),(-6,-12),(7,0),(-6,12),(-17,0)], [(-4,0),(7,-12),(19,0),(7,12),(-4,0)], [(-12,6),(13,-6)]]:
        for a,b in zip(points,points[1:]):c.line(x+a[0]*scale,y+a[1]*scale,x+b[0]*scale,y+b[1]*scale,1.75*scale,col)


class Film:
    glass_type=Glass
    typecase_type=Typecase

    def __init__(self,w=1920,h=1080,*,work=WORK):
        self.score=Score(work);self.readings=load_readings();self.g=self.glass_type(w,h);self.c=self.typecase_type(self.g.ctx);self.times=[q.start for q in self.score.cues]

    def caption_shot(self,q):return shot_at(q.start)

    def prepare_type(self,q,t,cam,a,stage,beat):return None,None

    def folio_name(self,j,p):
        self.c.label('chapter',SHOTS[j].name.upper(),239,992,18,tint(p[2],.94),1.6)

    def underlay(self,j,t,cam,alpha,beat):
        c=self.c;s=SHOTS[j];p=cam.palette;ink,red,muted,metal=p[2:6];c.view=cam.view(j,.73)
        # Sparse drafting arcs and register ticks, never a tiled stock background.
        ax,ay=s.art; r=s.size*1.16
        for start,extent in [(-2.77,.50),(-1.22,.49),(.46,.62),(2.71,.26)]:
            last=None
            for k in range(19):
                th=start+k/18*extent+t*.008*(-1 if j%2 else 1);pt=(ax+r*cos(th),ay+r*sin(th))
                if last:c.line(*last,*pt,1.05,tint(metal,.42*alpha))
                last=pt
            for k in range(7):
                a=start+extent*k/6+t*.008*(-1 if j%2 else 1);ll=8 if k in (0,3,6) else 4
                c.line(ax+(r+3)*cos(a),ay+(r+3)*sin(a),ax+(r+3+ll)*cos(a),ay+(r+3+ll)*sin(a),1.15,tint(metal,.56*alpha))
        c.view=cam.view(j,.53); head=(.04+t*.037+j*.146)%1
        last=path_point(0,j)
        for k in range(1,132):
            u=k/131; xx,yy=path_point(u,j);yy+=9*sin(u*10+t*.51+j); close=clamp(1-abs((u-head+.5)%1-.5)/.048)
            c.line(*last,xx,yy,1.18+close*1.75,tint(red,(.37+.52*close)*alpha));last=(xx,yy)
        x,y=path_point(head,j);y+=9*sin(head*10+t*.51+j);c.disc(x,y,2.9+beat*1.25,tint(red,alpha),8)

    def figure_note(self,j,t,cam,alpha):
        c=self.c;s=SHOTS[j];p=cam.palette;f=s.side=='L'; ax,ay=s.art; c.view=cam.view(j,.63,text=True)
        x=ax+(-1 if f else 1)*s.size*.82;y=ay-s.size*.91;sgn=-1 if f else 1
        c.line(x,y,x+sgn*25,y-22,1.4,tint(p[5],.65*alpha));c.line(x+sgn*25,y-22,x+sgn*69,y-22,1.4,tint(p[5],.65*alpha))
        c.label('figure','F.'+str(j+1).zfill(2),x+sgn*46,y-33,17,tint(p[4],.96*alpha),.9,'center')
        by=ay+min(333,s.size*1.08)+21
        label='Fig. '+str(j+1).zfill(2)+'  /  '+s.fig
        if j in (2,3,5,6,8,9):
            # Separate the engraving caption from long translations even at the furthest camera tilt.
            fx,_=c.view.at(ax,by);c.view=IDENTITY;c.text(label,fx,922,22,tint(p[4],.91*alpha),'italic',.15,'center')
        else:c.text(label,ax,by,25,tint(p[4],.99*alpha),'italic',.15,'center')

    def framework(self,t,cam,stage,beat):
        c=self.c;c.view=IDENTITY;p=cam.palette;ink,red,muted=p[2:5];s=SHOTS[stage]
        stamp(c,108,78,tint(red),1.13);c.label('masthead','NIGHT LOOM',149,85,24,tint(ink),3.3)
        c.label('micro','SOUND INTO THREAD',150,111,14.5,tint(muted),1.9)
        c.text('MIMI',1576,84,24,tint(ink),'roman',.8,'right');c.line(1600,67,1589,89,1.5,tint(red))
        c.text('初音ミク',1615,85,24,tint(ink),'jp',1.3);c.label('micro','VOCAL  /  01',1824,110,14.5,tint(muted),1.7,'right')
        # The folio and chapter edges remain stable while the wall behind them travels.
        c.line(94,948,1826,948,1.1,tint(muted,.45));prog=clamp(t/END)
        c.line(94,948,94+1732*prog,948,1.85,tint(red,.9))
        for st in STARTS[1:]:
            x=94+1732*st/END;c.line(x,944,x,952,1.3,tint(muted,.78))
        c.label('folio','PLATE',96,992,17,tint(muted),1.8);c.text(f'{stage+1:02d}',170,994,30,tint(red),'italic');c.line(221,973,215,994,1.3,tint(muted))
        self.folio_name(stage,p)
        c.label('folio','A TYPOGRAPHIC NOCTURNE',965,991,16.5,tint(muted),2.25,'center')
        tsec=int(t);c.text(f'{tsec//60:02d}:{tsec%60:02d}  /  03:12',1825,992,18,tint(muted),'mono',1.2,'right')

    def card(self,j,t,cam,alpha):
        if alpha<.01:return
        c=self.c;p=cam.palette;s=SHOTS[j];ink,red,muted=p[2:5];left=s.side=='L'; x=145 if left else 951
        c.view=cam.view(j,.32,text=True); local=t-s.start
        def col(k,a=1):return tint(k,alpha*a)
        if j==0:
            intro=ease((t-.16)/.92);col0=lambda k,a=1:tint(k,alpha*a*intro)
            c.line(x,337,x+63*intro,337,3.5,col0(red));c.label('cue','01   /   OVERTURE',x+81,344,21,col0(muted),2.1)
            name='よるつむぎ'; run=x
            for k,ch in enumerate(name):
                e=ease((t-.28-.095*k)/.78);sz=162; c.glyph(ch,run+20*(1-e),563+49*(1-e),sz,tint(ink,alpha*e),'display',-.042*(1-e));run+=sz-2
            c.text('Yorutsumugi',x+3,657,65,col0(red),'italic',.05);c.line(x+380,642,x+484,642,1.5,col0(muted,.75))
            c.text('夜纺',x+506,650,31,col0(ink),'cn',4)
            c.label('credit','MUSIC & WORDS  /  MIMI',x+4,742,18,col0(muted),2.1)
        elif j==10:
            c.label('cue','11   /   COLOPHON',x,344,21,col(muted),2.1);c.line(x,362,x+63,362,2.6,col(red))
            c.text('夜',x-5,612,222,col(ink),'fine');c.text('よるつむぎ',x+252,497,69,col(ink),'display',1)
            c.text('Yorutsumugi',x+255,572,48,col(red),'italic')
            c.label('credit','MUSIC & WORDS',x+6,698,18,col(muted),2.0);c.text('MIMI',x+236,700,29,col(ink),'roman',.6)
            c.label('credit','VOCAL',x+6,749,18,col(muted),2.0);c.text('初音ミク',x+236,750,27,col(ink),'jp',1.4)
        else:
            tab={1:('経糸','The warp','LONGITUDINAL STUDY'),4:('緯糸','The weft','TRANSVERSE STUDY'),7:('余韻','Resonance','AFTER THE VOICE')}
            if j not in tab:return
            ja,en,strip=tab[j];c.label('cue','INTERLUDE  /  '+str(j+1).zfill(2),x,350,20,col(muted),2.2)
            c.text(ja,x-4,570,166,col(ink),'fine',5);c.line(x+365,514,x+461,514,1.65,col(red))
            c.text(en,x+4,653,66,col(red),'italic');c.label('credit',strip,x+4,730,18,col(muted),2.3)

    def active_cue(self,t):
        i=bisect_right(self.times,t+.025)-1
        if i<0:return None,0.
        q=self.score.cues[i];nxt=self.times[i+1] if i+1<len(self.times) else END
        tail=.47 if q.idx!=20 else 1.03
        stop=min(nxt-.025,q.end+tail)
        if t>stop:return None,0.
        span=min(.16,max(.055,(q.end-q.start)*.17));a=ease((t-q.start+.045)/span)
        if nxt-q.end>.52:a*=ease((stop-t)/min(.30,tail))
        return q,a

    def reading_line(self,q,t,cam,j,x,y,a):
        # Place the pronunciation next to its large Japanese source, not next to the translation.
        c=self.c;p=cam.palette;row=self.readings[q.idx];words=row['words'];assert abs(row['start']-q.start)<.005
        c.view=cam.view(j,.22,text=True);xx=x+35;limit=822 if SHOTS[j].side=='L' else 801
        base=blend(p[4],p[2],.56);spacing=.18;gap=11.8; maxsize=37.
        nominal=sum(c.length(w['roman'],1,'italic') for w in words)
        size=min(maxsize,(limit-gap*(len(words)-1)-spacing*sum(len(w['roman'])-1 for w in words))/max(.01,nominal))
        c.line(x,y-11,x+20,y-11,1.8,tint(p[3],a*.87))
        for w in words:
            hot=ease((t-w['start']+.038)/.092)*(1-ease((t-w['end'])/.092))
            col=blend(base,p[3],hot*.98);c.text(w['roman'],xx,y,size,tint(col,a*.985),'italic',spacing)
            xx+=c.length(w['roman'],size,'italic',spacing)+gap

    def caption(self,q,t,cam,a):
        if a<.003:return
        c=self.c;p=cam.palette;ink,red,muted=p[2:5];j=self.caption_shot(q);s=SHOTS[j];left=s.side=='L'; x=(143 if left else 945)
        c.view=cam.view(j,.26,text=True)
        vertical=q.idx in (2,11,22); short=(q.split==0); words=q.glyphs; n=len(words);dur=q.end-q.start
        lead='VOCALISE' if q.idx==20 else ('REFRAIN' if j in (3,9) else 'VOICE')
        c.line(x,308,x+51,308,3,tint(red,a));c.label('cue',f'{lead}   /   {q.idx+1:02d}',x+68,315,19,tint(muted,a),2.2)
        grp=[list(range(n))] if short else [list(range(0,q.split)),list(range(q.split,n))]
        for ix in grp:
            while ix and words[ix[0]][0].isspace():ix.pop(0)
            while ix and words[ix[-1]][0].isspace():ix.pop()
        face='italic' if q.idx==20 else ('display' if short else 'jp')
        if vertical:
            size=min(80,389/max(len(ix) for ix in grp));gap=size*1.025
        elif short:
            size=min(178,817/max(1,n));gap=0
        else:
            maxem=max(c.length(''.join(words[i][0] for i in ix),100,face,-1.55)/100 for ix in grp)
            size=min(126.,812/max(maxem,.1));gap=0
        for row,ix in enumerate(grp):
            if vertical:
                xx=x+477-row*120; yy=320+size+row*20
            else:
                xx=x+(0 if row==0 else (52 if q.idx%3 else 76));yy=(592 if short else 482+row*(size*1.12+18))
            for seq,i in enumerate(ix):
                ch,tm,span=words[i];age=t-q.start
                delay=min(.13,(i*.011)) if dur>.90 else 0.; ent=ease((age+.045-delay)/(.23 if dur>1 else .10))
                if t<tm:hot=0.; spoken=0.
                else:hot=(1-ease((t-tm-span*.82)/max(.13,min(.43,span*.58))));spoken=1.
                old=blend(muted,ink,.67+.33*spoken); color=blend(old,red,hot*.95)
                sn=.032*(1-ent)*(-1 if row else 1); dx=(1-ent)*(-17 if row else 17); dy=(1-ent)*(26 if not vertical else 15)-hot*1.55
                adv=c.glyph(ch,xx+dx,yy+dy,size,tint(color,a*(.20+.80*ent)),face,sn)
                if hot>.70 and not ch.isspace():
                    if vertical:c.line(xx+size*1.04,yy-size*.62,xx+size*1.04,yy-size*.30,1.8,tint(red,.80*a*hot))
                    else:c.line(xx+adv*.29,yy+size*.135,xx+adv*.70,yy+size*.135,2.15,tint(red,.80*a*hot))
                if vertical:yy+=gap
                else:xx+=adv-size*.015
        reading_y=798 if vertical else (705 if short else max(697,482+size*1.12+18+74))
        self.reading_line(q,t,cam,j,x,reading_y,a)
        # Chinese uses an SC serif sister to the JP headline, not Japanese regional glyphs.
        c.view=IDENTITY;zh=q.zh;tracking=1.1;zs=min(43.,(1230-tracking*(len(zh)-1))/max(1,c.length(zh,1,'cn',0)));ww=c.length(zh,zs,'cn',tracking)
        c.text(zh,960,881,zs,tint(ink,a*.985),'cn',tracking,'center'); x1=960-ww/2; x2=960+ww/2
        c.line(x1-58,866,x1-19,866,1.8,tint(red,.88*a));c.line(x2+19,866,x2+58,866,1.8,tint(red,.88*a))

    def draw(self,t):
        energy,attack,bass,beat=self.score.at(t);cam=Camera(t,self.score,energy,beat)
        a,b=cam.a,cam.b;g=self.g
        # Crossing from dark ink to light paper is a travelling edge, not a muddy gray dissolve.
        if a!=b and (sum(SHOTS[a].palette[0])>1.45)!=(sum(SHOTS[b].palette[0])>1.45):
            for idx,j in enumerate((a,b)):
                cam.stages=[(j,1.)];cam.palette=SHOTS[j].palette;g.target(idx);self.paint(t,cam,energy,attack,bass,beat,j)
            x,y=SHOTS[b].wall;xx,yy=SHOTS[a].wall;g.page_turn(cam.k,(x-xx+.22*(y-yy),.82*(y-yy)-.15*(x-xx)),b)
        else:
            g.target();self.paint(t,cam,energy,attack,bass,beat,cam.b if cam.k>=.5 else cam.a)

    def paint(self,t,cam,energy,attack,bass,beat,stage):
        p=cam.palette;c=self.c;g=self.g
        centers=[];rads=[]
        for j,k in cam.stages:
            v=cam.view(j,.64);s=SHOTS[j];centers.append(v.at(*s.art));rads.append(s.size*1.14*v.scale)
        center=centers[0] if len(centers)==1 else blend(centers[0],centers[1],cam.k)
        rad=rads[0] if len(rads)==1 else mix(*rads,cam.k)
        g.ground(t,p,center,rad,(cam.x*.11,cam.y*.11),energy)
        c.begin()
        for j,k in cam.stages:self.underlay(j,t,cam,ease(min(1.,k*1.85)),beat)
        g.text(c.records,c.tex)
        q,a=self.active_cue(t);prepared,folio=self.prepare_type(q,t,cam,a,stage,beat)
        self.sculptures(t,cam,attack,bass,beat)
        c.begin()
        for j,k in cam.stages:self.figure_note(j,t,cam,ease(k))
        for j,k in cam.stages:
            if j in (0,1,4,7,10):self.card(j,t,cam,ease(k)*(1-a if q else 1.))
        if prepared is not None:c.records.extend(prepared)
        elif q:self.caption(q,t,cam,a)
        if folio is None:self.framework(t,cam,stage,beat)
        else:c.records.extend(folio)
        fade=max(1-ease(t/.54),ease((t-(END-1.65))/1.65));
        if fade:c.view=IDENTITY;c.box(0,0,1920,1080,tint((.024,.044,.068),fade))
        g.text(c.records,c.tex)

    def sculptures(self,t,cam,attack,bass,beat):
        g=self.g;p=cam.palette
        for j,k in cam.stages:
            if k<.001:continue
            s=SHOTS[j];v=cam.view(j,.96);ax,ay=v.at(*s.art);u=t-s.start
            tilt,yaw,roll=s.rotor
            if s.mesh in ('flower','aster'):
                angles=(tilt+.095*sin(.30*u),yaw+.14*sin(.20*u),roll+u*.023)
            elif s.mesh in ('moon','spindle','knot'):
                angles=(tilt+.12*sin(u*.23),yaw+u*(.108 if s.mesh=='moon' else .17),roll+.06*sin(.24*u))
            else:angles=(tilt+.21*sin(.20*u),yaw+.36*sin(.15*u+.2),roll+.10*sin(.22*u))
            g.sculpture(s.mesh,(ax,ay),s.size*v.scale*(1+.008*bass+.005*beat),angles,v.angle,ease(min(1.,k*1.85)),t,p,beat,attack)
