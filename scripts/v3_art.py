"""Original cut-paper paintings for Nightbloom. Regenerate the transparent separations offline.

The two engraved corollas use the actual V1/V2 3-D pen paths, not a screenshot or a similar flower.
The sky, clouds, paper lighting and the moon are painted separately in the moving stage.
"""
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from plates import flower as engraved_flower
from project import ROOT

STUDY=ROOT/'temp'/'03-月夜绘本'; ART=STUDY/'01-分层原画'; TEST=STUDY/'02-试镜'; AUDIT=STUDY/'03-核验'
DELIVERY=ROOT/'output'/'03-月夜绘本'
W,H=2304,1080

def rgb(hexcode):return tuple(bytes.fromhex(hexcode))
def mix(a,b,f):return tuple(int(np.clip(x+(y-x)*f,0,255)) for x,y in zip(a,b))
def pts(a):return [tuple(p) for p in np.asarray(a,dtype=float)]
def bz(a,b,c,d,n=60):
    t=np.linspace(0,1,n)[:,None];return (1-t)**3*np.array(a)+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*np.array(d)
def normal(path):
    v=np.gradient(path,axis=0);return np.stack([-v[:,1],v[:,0]],1)/np.maximum(.001,np.linalg.norm(v,axis=1)[:,None])
def stroke(d,path,color,width=1):d.line(pts(path),fill=color,width=max(1,round(width)),joint='curve')
def ribbon(d,path,width,color):
    half=normal(path)*np.broadcast_to(np.asarray(width),len(path))[:,None]*.5
    d.polygon(pts(np.concatenate([path+half,(path-half)[::-1]])),fill=color)
def transparent(size):return Image.new('RGBA',size,(0,0,0,0))

class LargeBrush:
    """Rasterize the vector paths at optical resolution, not by enlarging already-rasterized outlines."""
    def __init__(self,im,s):self.d=ImageDraw.Draw(im);self.s=s
    def xy(self,p):
        a=np.asarray(p,dtype=float)*self.s
        return pts(a) if a.ndim==2 else tuple(a)
    def polygon(self,p,fill):self.d.polygon(self.xy(p),fill=fill)
    def line(self,p,fill,width=1,joint=None):self.d.line(self.xy(p),fill=fill,width=max(1,round(width*self.s)),joint=joint)
    def ellipse(self,p,fill):self.d.ellipse(self.xy(p),fill=fill)
    def point(self,p,fill):self.d.point(self.xy(p),fill=fill)

def grass(d,x,y,h,bend,spread,col,blade=True):
    p=bz((x,y),(x+bend*.10,y-h*.43),(x+bend*.57,y-h*.83),(x+bend,y-h),16)
    u=np.linspace(0,1,len(p));rad=spread*(.15+.85*np.sin(np.pi*(.12+u*.86))**.8)*(1-u**2.8)
    ribbon(d,p,rad,col)
    if not blade:return p

def pine(d,x,y,h,col,rng):
    w=h*rng.uniform(.13,.22);d.polygon([(x-1.1,y),(x,y-h),(x+1,y)],fill=col)
    for j in range(5):
        f=.25+.155*j;sy=y-h+h*f;half=w*f; summit=sy-h*(.23+.035*j)
        d.polygon([(x,summit),(x+half*.40,sy-h*.11),(x+half,sy+rng.uniform(-2,1)),(x,sy-h*.048),(x-half*.94,sy+rng.uniform(-2,1)),(x-half*.42,sy-h*.11)],fill=col)

def profile(knots,rng,amount):
    x=np.arange(W);y=np.interp(x,np.linspace(0,W-1,len(knots)),knots)
    for step,amp in [(81,.62),(19,.26),(6,.12)]:
        k=np.arange(0,W+step,step);y+=np.interp(x,k,rng.normal(0,amp*amount,len(k)))
    return y

def ridge_layer(d,h,base,lit,shadow,rng,trees=False):
    xs=np.arange(0,W,2);d.polygon([(0,H),(0,h[0])]+pts(np.c_[xs,h[xs]])+[(W,h[-1]),(W,H)],fill=base)
    # Individually cut ridge faces with broken pencil marks following the slope, not a wire mesh.
    for x in range(0,W-2,8):
        j=min(W-1,x+rng.integers(10,38)); y=h[x]; dy=rng.uniform(11,92);xx=x+rng.uniform(-34,15)
        d.polygon([(x,y+1),(j,h[j]+1),(xx+6,y+dy*.79),(xx,y+dy),(x+4,y+dy*.27)],fill=mix(base,lit if h[j]>y else shadow,rng.uniform(.09,.38)))
    for _ in range(1900):
        x=rng.integers(0,W);y=h[x]+rng.exponential(40)+6;l=rng.uniform(2,18);dr=rng.uniform(-7,3)
        d.line((x,y,x+dr,y+l),fill=mix(base,shadow if rng.random()<.57 else lit,rng.uniform(.05,.26)),width=1)
    if trees:
        for x in range(1,W-1,3):
            height=rng.uniform(2,6)+5*(1+np.sin(x*.015));pine(d,x,h[x]+3,height,mix(base,shadow,.38),rng)

def ridges(dawn):
    im=transparent((W,H));d=ImageDraw.Draw(im);r=np.random.default_rng(72)
    palettes=[('62718c','b49d9f','53637e'),('495b78','8a7791','3b4e6b')] if not dawn else [('a48c96','e3b69e','8c8195'),('716c82','c49596','5b657d')]
    for knots,p,tr in zip([[708,675,702,668,616,631,559,580,534,560,465,497,425,477,518,438,467,402],[764,732,697,713,674,658,686,647,626,645,577,600,562,603,571,499,557,527]],palettes,[False,True]):
        h=profile(knots,r,12);ridge_layer(d,h,*[rgb(c) for c in p],r,tr)
    return im

def mere(dawn):
    im=transparent((W,H));d=ImageDraw.Draw(im);r=np.random.default_rng(250)
    top=rgb('586b82' if not dawn else '988695');bot=rgb('273c57' if not dawn else '576578');silver=rgb('b3b0ab' if not dawn else 'ffca9e')
    for y in range(687,H):d.line((0,y,W,y),fill=mix(top,bot,min(1,(y-687)/270)))
    for _ in range(2200):
        y=r.uniform(689,954);x=r.uniform(0,W);l=(3+(y-689)*.14)*r.uniform(.18,2.6);f=np.exp(-((x-1670)/(78+(y-685)*.9))**2)
        col=mix(mix(top,bot,min(1,(y-687)/270)),silver,r.uniform(.035,.15)+f*r.uniform(.12,.46));d.line((x,y,x+l,y+r.uniform(-.8,.8)),fill=col,width=1 if y<810 else r.integers(1,3))
    base=rgb('334759' if not dawn else '675f73');light=rgb('65717c' if not dawn else 'ae8981');shadow=rgb('293d53' if not dawn else '505770')
    # A wooded promontory breaks the mirror of the lake. The flat/silver bands are the far shore.
    xs=np.arange(0,1460,3);edge=624+95*(xs/1460)**.87+8*np.sin(xs*.012)+5*np.cos(xs*.037)
    d.polygon(pts(np.c_[xs,edge])+[(1465,721),(1310,727),(980,733),(540,749),(0,771)],fill=base)
    for x,y in zip(xs[::2],edge[::2]):
        h=(1-x/1460)**.55*r.uniform(9,39)+3;pine(d,x,y+4,h,mix(base,shadow,r.random()*.7),r)
    for _ in range(460):
        x=r.uniform(0,1450);y=np.interp(x,xs,edge)+r.uniform(0,8);d.line((x,y,x+r.uniform(4,16),y+1),fill=mix(base,light,r.uniform(.12,.36)))
    return im

def bank_height(dawn):
    knots=[880,852,848,873,902,920,928,915,931,903,877,846,808,782,760,730,707] if not dawn else [885,866,851,871,894,911,906,874,851,828,779,748,714,697,669,651,626]
    return profile(knots,np.random.default_rng(910),5)

def bank(dawn):
    im=transparent((W,H));d=ImageDraw.Draw(im);r=np.random.default_rng(981);x=np.arange(W);h=bank_height(dawn)
    main=rgb('263541' if not dawn else '46505a');shadow=rgb('172733' if not dawn else '2f3c4a');light=rgb('686652' if not dawn else 'a89574')
    d.polygon([(0,H)]+pts(np.c_[x[::3],h[::3]])+[(W,h[-1]),(W,H)],fill=main)
    for j in range(9700):
        xx=r.integers(0,W);yy=h[xx]+r.exponential(66);l=r.uniform(2,12)*(1+.007*max(0,yy-850));dx=r.uniform(1,6)
        c=mix(main,light if j%3 else shadow,r.uniform(.05,.46));d.line((xx,yy,xx+dx,yy-l),fill=c,width=1 if l<13 else 2)
    for _ in range(1050):
        xx=r.integers(0,W);yy=h[xx]+r.uniform(0,8);l=r.uniform(4,18);d.line((xx,yy,xx+r.uniform(-3,7),yy-l),fill=mix(main,light,r.uniform(.06,.40)))
    if dawn:
        for _ in range(27):
            cx=r.uniform(1300,W);cy=h[min(W-1,round(cx))]+r.uniform(3,86)
            for _ in range(r.integers(6,20)):
                xx=np.clip(cx+r.normal(0,24),1,W-1);yy=max(cy+r.normal(0,5),h[int(xx)]);hh=r.uniform(2,9);col=mix(main,rgb('d4a185'),r.uniform(.24,.61));d.line((xx,yy+hh,xx+1,yy),fill=mix(main,light,.55));d.ellipse((xx-2,yy-1,xx+2,yy+1),fill=col)
    return im

def leaf(d,a,tip,bow,width,scale=1.,light=1.):
    a,tip=np.asarray(a),np.asarray(tip);v=tip-a;n=np.array([-v[1],v[0]])/np.linalg.norm(v);center=bz(a,a+.32*v+n*bow,a+.72*v+n*bow*.7,tip,53)
    u=np.linspace(0,1,len(center));norm=normal(center);rad=width*np.sin(np.pi*u)**.9*(1.04-.32*u)*(1+.038*np.sin(13*np.pi*u));l=center+norm*rad[:,None];rr=center-norm*rad[:,None]*.65
    col=lambda s:mix(rgb('243849'),rgb(s),light)
    d.polygon(pts(np.r_[l,rr[::-1]]),fill=col('466261'));d.polygon(pts(np.r_[l,center[::-1]]),fill=col('698076'))
    stroke(d,l,col('a4a085'),1.5*scale);stroke(d,center,col('bbb28c'),1.9*scale)
    for k in range(5,len(u)-6,4):
        end=min(k+9,len(u)-1);stroke(d,bz(center[k],center[k]+(l[end]-center[k])*.55,l[end]-.07*v,l[end],13),col('8b9780'),scale)
        stroke(d,np.array([center[k],rr[end]]),col('678079'),scale)

def stem(d,a,b,c,end,w):
    p=bz(a,b,c,end,80);u=np.linspace(0,1,len(p));width=w*(1-.76*u);ribbon(d,p,width,rgb('384e52'));ribbon(d,p+normal(p)*width[:,None]*.31,width*.28,rgb('a39772'));return p

def at_y(curve,y):return curve[np.argmin(abs(curve[:,1]-y))]

def starhead(d,cx,cy,r,angle=0):
    """Uneven, back-lit petals and sepals, ochre veins, reflected paper and a pinprick of pollen."""
    rng=np.random.default_rng(721);center=np.array([cx,cy])
    for layer,count,gain in [(0,5,.77),(1,5,1.)]:
        for j in ([3,4,2,0,1] if layer else range(count)):
            th=j*2*np.pi/count+angle+layer*.52;unit=np.array([np.cos(th),np.sin(th)*.83]);tangent=np.array([-np.sin(th),np.cos(th)*.83]);u=np.linspace(0,1,60);rr=r*gain*(1+.13*np.sin(j*3.8+layer));sp=center+rr*(u[:,None]*unit+(np.sin(u*np.pi)*.132+u*u*.14)[:,None]*tangent);width=rr*(.09*np.sin(u*np.pi)+.26*np.sin(u*np.pi)**.72)*(1-.35*u);width[-1]=0
            left=sp+tangent*width[:,None];right=sp-tangent*(width*(.75+.21*u))[:,None];base=rgb(['a37d79','b58b83','bd8e83','9c828b','c3a18b'][j]) if layer else rgb('837787')
            d.polygon(pts(np.r_[left,right[::-1]]),fill=base);d.polygon(pts(np.r_[sp,right[::-1]]),fill=mix(base,rgb('f7d19b'),.54));stroke(d,left,rgb('ffdfaa' if layer else 'dcb78e'),max(1,r/75));stroke(d,right,rgb('dfaf91'),1)
            for fraction in (-.73,-.43,0,.37,.68):
                p=sp+tangent*(width*fraction*np.sin(np.pi*u*.85))[:,None];stroke(d,p,mix(base,rgb('ffe1ab'),.64 if fraction==0 else .32),max(1,r/100))
            for k in range(24):
                idx=rng.integers(4,52);p=sp[idx]+tangent*width[idx]*rng.uniform(-.6,.65);d.point(tuple(p),fill=rgb('e4bca1'))
    for j in range(15):
        th=j*2.4;rr=r*(.16+.09*np.sin(j*.8));q=(cx+rr*np.cos(th),cy+rr*np.sin(th)*.68);d.line((cx,cy,*q),fill=rgb('cf965d'),width=max(1,int(r/66)));v=max(1.1,r/37);d.ellipse((q[0]-v,q[1]-v,q[0]+v,q[1]+v),fill=rgb('ffe0a1'))
    d.ellipse((cx-r*.055,cy-r*.055,cx+r*.055,cy+r*.055),fill=rgb('fff0c6'))

def lantern():
    im=transparent((1600,2080));d=LargeBrush(im,2)
    spine=stem(d,(595,1060),(542,689),(326,479),(347,281),14);branch=stem(d,at_y(spine,696),(462,538),(496,409),(548,366),8);stem(d,at_y(spine,538),(299,477),(248,441),(229,391),6)
    leaf(d,at_y(spine,735),(703,510),52,37);leaf(d,at_y(spine,610),(145,475),-42,43);leaf(d,at_y(spine,675),(337,508),-9,19,.8);leaf(d,at_y(branch,508),(619,441),19,19,.8);leaf(d,at_y(spine,408),(278,322),-16,17,.8)
    starhead(d,548,366,48,-1.21);starhead(d,229,391,24,-.7);starhead(d,347,281,173,-1.39)
    return im

def etched(full):
    s=3 if full else 2;im=transparent((900*s,1080*s));d=LargeBrush(im,s);cx,cy=448,314
    spine=stem(d,(594,1093),(572,832),(376,564),(cx,cy),15);branch=stem(d,at_y(spine,803),(546,690),(619,647),(655,588),7)
    leaf(d,at_y(spine,741),(174,559),-39,52);leaf(d,at_y(spine,833),(747,588),52,43);leaf(d,at_y(spine,528),(302,412),-28,23);leaf(d,at_y(branch,696),(661,647),12,16)
    starhead(d,655,586,31,-1.3)
    data=engraved_flower(full); groups=np.split(data,np.flatnonzero(data[1:,10]==0)+1);ang=(.22 if full else .29,.08,-.14 if full else -.20);ax,ay,az=ang
    def project(g):
        p=np.vstack([g[:,:3],g[-1,3:6]]).astype(float);x,y,z=p.T.copy();y,z=y*np.cos(ax)-z*np.sin(ax),y*np.sin(ax)+z*np.cos(ax);x,z=x*np.cos(ay)+z*np.sin(ay),-x*np.sin(ay)+z*np.cos(ay);x,y=x*np.cos(az)-y*np.sin(az),x*np.sin(az)+y*np.cos(az);k=(250 if full else 255)*2.95/(2.95-z*.48)
        return np.stack([cx+x*k,cy+y*k],1)
    idx=0;veins=13 if full else 10
    for layer,n in enumerate((10,9,7) if full else (8,7,7)):
        for j in range(n):
            paths=[project(g) for g in groups[idx:idx+veins]];idx+=veins
            shade=rgb(['926e74','ad7979','b78e7a','967279'][j%4]) if full else rgb(['73617a','7d657c','796476','8c737e'][j%4]);paper=rgb('f5c797' if full else 'd9ad88')
            for k,(lo,hi) in enumerate(zip(paths,paths[1:])):
                for a in range(0,len(lo)-1,3):
                    b=min(len(lo)-1,a+3);u=a/(len(lo)-1);v=k/(veins-1);shadow=mix(rgb('593f55' if full else '40415f'),shade,.25+.60*u);light=.10+.30*u+.20*np.sin(v*np.pi*.97)**2+.09*np.cos(j*2.3+u*4)
                    d.polygon(pts(np.r_[lo[a:b+1],hi[a:b+1][::-1]]),fill=mix(shadow,paper,light))
            for k,p in enumerate(paths):
                thick=2 if k in (0,veins-1) else 1; c=mix(shade,paper,.82 if k in (0,veins-1) else (.30+.24*(k%4)/3));stroke(d,p,c,thick)
    # Re-ink the unbroken original outlines so the recognizable V2 filigree survives overlaps.
    for i,g in enumerate(groups[:-1]):
        edge=i%veins in (0,veins-1);color=rgb('f3c69c' if full else 'e0b68d') if edge else (rgb('bc877e' if full else '9d8490'))
        if edge or i%veins%2==0:stroke(d,project(g),color,1)
    stroke(d,project(groups[-1]),rgb('f2cb8e'),2)
    return im

def plume(d,x,y,length,angle,r,col,lit):
    a=np.array([x,y]);axis=np.array([np.sin(angle),-np.cos(angle)]);n=np.array([-axis[1],axis[0]]);t=np.linspace(0,1,31);sp=a+length*t[:,None]*axis+(.16*length*t*t)[:,None]*n
    for j in range(2,27):
        u=t[j];w=.14*length*np.sin(np.pi*u)**.8
        for sg in (-1,1):
            q=sp[j]+sg*n*w*r.uniform(.65,1.0)+axis*length*.21;tip=q+axis*length*r.uniform(.07,.17)+sg*n*w*.23
            p=bz(sp[j],sp[j]+axis*length*.08,q,q,12);ribbon(d,p,np.sin(np.linspace(.09,np.pi,len(p)))*max(1.3,length*.043),mix(col,lit,r.uniform(.10,.57)));stroke(d,np.array([q,tip]),mix(col,lit,.33),1)
    stroke(d,sp,lit,max(1,length/85))

def reeds():
    im=transparent((W,H));d=ImageDraw.Draw(im);r=np.random.default_rng(907)
    for cx,num,tall in [(120,68,480),(370,40,216),(735,17,92),(1270,30,93),(1580,22,125),(1900,34,255),(2130,85,450),(2290,42,545)]:
        for j in range(num):
            x=cx+r.normal(0,63);y=r.uniform(1050,1170);h=tall*r.uniform(.35,1.12);bend=r.uniform(-.39,.53)*h
            col=mix(rgb('172735'),rgb('485658'),r.uniform(.0,.60));p=grass(d,x,y,h,bend,r.uniform(4,14) if j%5 else 3,col,False)
            if j%7==0:plume(d,*p[-1],h*r.uniform(.13,.23),np.arctan2(bend*1.25,h),r,col,mix(col,rgb('aea17f'),r.uniform(.35,.75)))
    return im

def stars():
    im=transparent((W,H));d=ImageDraw.Draw(im);r=np.random.default_rng(1057)
    for _ in range(450):
        x=r.uniform(0,W);y=r.uniform(0,620);sz=r.choice([.55,.75,1.,1.35,1.9],p=[.30,.30,.22,.14,.04]);a=int(r.uniform(30,138)*np.clip((640-y)/230,.25,1));d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=(240,214,173,a))
    for x,y,k in [(323,192,3.3),(783,115,2.9),(1190,233,4.1),(1550,119,5.0),(1819,301,3.1),(2094,218,4.0),(1461,338,2.6)]:
        d.polygon([(x,y-k*1.5),(x+k*.23,y-k*.24),(x+k,y),(x+k*.23,y+k*.24),(x,y+k*1.5),(x-k*.23,y+k*.24),(x-k,y),(x-k*.23,y-k*.24)],fill=(255,224,177,170))
    return im

def cloud():
    w,h=1300,320;r=np.random.default_rng(82);yy,xx=np.mgrid[0:h,0:w];x=xx/w;y=yy/h
    def field(nx,ny):
        z=Image.fromarray(r.integers(0,255,(ny,nx),dtype=np.uint8));return np.asarray(z.resize((w,h),Image.Resampling.BICUBIC),float)/255.-.5
    n=field(15,5)*.62+field(46,9)*.24+field(112,29)*.10+field(360,81)*.045
    center=.48-.13*np.sin(x*6.1)+.13*np.sin(x*12.4+.8)+n*.14
    thick=(.13+.10*np.sin(x*7+.1)**2)*np.sin(np.pi*x)**.53
    inside=thick-abs(y-center)+n*.29;body=np.clip(inside*7.,0,1)**1.25*np.clip(np.sin(np.pi*x)*2.,0,1)
    edge=np.exp(-((y-center-thick*.48-n*.18)/.036)**2);c=np.clip(.28+n*.7+edge*.34+(y-center)*1.1,0,1)
    lo=np.array([84,98,130]);hi=np.array([225,176,154]);col=lo+(hi-lo)*c[:,:,None];return Image.fromarray(np.dstack([col.astype('u1'),(155*body).astype('u1')]))

def pigment(im,seed):
    """A small, fixed paper/pigment variation in the actual painting; it does not flicker per frame."""
    r=np.random.default_rng(seed);a=np.array(im);h,w=a.shape[:2]
    v=np.asarray(Image.fromarray(r.integers(0,256,(max(4,h//14),max(4,w//15)),dtype='u1')).resize((w,h),Image.Resampling.BICUBIC),dtype='f4')/255.-.5
    grain=np.clip(r.normal(0,1.55,(h,w))+v*7,-7.5,7.5);a[:,:,:3]=np.clip(a[:,:,:3].astype('f4')+grain[:,:,None],0,255).astype('u1');return Image.fromarray(a)

def prepare():
    ART.mkdir(parents=True,exist_ok=True); version=hashlib.sha256(Path(__file__).read_bytes()+(Path(__file__).with_name('plates.py')).read_bytes()).hexdigest()
    makers={'01-stars':stars,'02-cloud':cloud,'03-ridge-night':lambda:ridges(False),'04-ridge-dawn':lambda:ridges(True),'05-lake-night':lambda:mere(False),'06-lake-dawn':lambda:mere(True),'07-bank-night':lambda:bank(False),'08-bank-dawn':lambda:bank(True),'09-foreground':reeds,'10-starflower':lantern,'11-first-bloom':lambda:etched(False),'12-full-bloom':lambda:etched(True)}
    stamp=ART/'palette.sha256'; paths={s:ART/(s+'.png') for s in makers}
    if not(stamp.is_file() and stamp.read_text().strip()==version and all(p.is_file() for p in paths.values())):
        for i,(name,maker) in enumerate(makers.items()):
            im=maker();(im if i<2 else pigment(im,120+i)).save(paths[name],compress_level=3);print('paint:',name,flush=True)
        stamp.write_text(version+'\n',encoding='ascii')
    return paths

if __name__=='__main__':prepare()
