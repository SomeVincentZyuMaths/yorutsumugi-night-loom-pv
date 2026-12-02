"""Score, color script, plate positions and a camera travelling around a single virtual print wall."""
from dataclasses import dataclass
from bisect import bisect_right
from math import sin,cos,pi,hypot
from typecase import View

def clamp(x):return min(1.,max(0.,x))
def ease(x):x=clamp(x);return x*x*(3-2*x)
def smoother(x):x=clamp(x);return x*x*x*(x*(x*6-15)+10)
def mix(x,y,k):return x+(y-x)*k
def blend(a,b,k):return tuple(mix(x,y,k) for x,y in zip(a,b))
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def inks(s):return tuple(rgb(h) for h in s.split())
# substrate, light, text, vermilion, secondary text, engraving, gilding
NAVY=inks('0b1729 263d54 f8edda ff795e a9bac5 b1c9cb f3bd82')
TEAL=inks('0b2029 1f464b f6ebd8 ff8566 abc6c2 a9cdbe eac186')
INDIGO=inks('161c32 354460 f6ead4 ff8068 b1bace b9c7d8 f3c48c')
CREAM=inks('ede0c6 f5e9ce 29232a a9392c 6b625b 735950 a85c3e')
WINE=inks('251322 583040 f7e7d1 ff997b d5b5b6 e0afa4 fac78d')
PEARL=inks('f0e2c9 fff0d7 30212b a22d2b 695a55 84514f be7044')
DUSK=inks('1a2237 4e4c64 f7ebd3 ff967d c4bfc6 d6c4c3 face9c')

@dataclass(frozen=True)
class Shot:
    start:float; span:float; mesh:str; name:str; fig:str; side:str; art:tuple; size:float; wall:tuple; move:tuple; rotor:tuple; palette:tuple

# move: start X/Y/zoom/roll(deg) -> end X/Y/zoom/roll. Art, typography and paper have different depths.
SHOTS=[
 Shot(0,0,'spindle','Overture','The silk spindle','L',(1402,498),286,(0,0),(108,-32,1.15,-3.2,-45,14,.995,1.2),(.16,.15,-.34),NAVY),
 Shot(17.12,1.75,'loom','Warp','Woven plane','R',(521,499),335,(1540,-540),(-85,32,1.11,3.4,67,-22,1.00,-1.9),(.28,.07,-.21),TEAL),
 Shot(34.40,.79,'moon','Moon phase','Lunar parallels','L',(1418,485),273,(3180,-270),(-61,-12,1.00,-1.5,49,14,1.065,1.1),(.04,-.13,-.25),INDIGO),
 Shot(51.45,.64,'flower','First bloom','Petal sections','R',(510,486),317,(3210,-1630),(57,8,1.015,1.6,-52,-12,1.075,-1.6),(.27,.07,-.12),CREAM),
 Shot(69.08,1.28,'ribbon','Weft','Continuous ribbon','L',(1376,485),335,(1720,-2170),(92,-21,1.16,-4.1,-76,21,.985,2.6),(.24,-.24,-.13),NAVY),
 Shot(84.91,.92,'wave','Undertone','Acoustic relief','L',(1421,501),320,(90,-2020),(-51,24,1.,-1.4,59,-19,1.065,1.65),(.39,-.02,-.23),TEAL),
 Shot(101.24,.63,'knot','Tension','Trefoil, wound','R',(497,496),334,(-1440,-1470),(68,-20,1.07,2.5,-55,17,1.025,-2.4),(.24,.19,-.14),WINE),
 Shot(125.72,1.46,'eye','Resonance','The needle eye','L',(1404,489),331,(-2320,-390),(-72,25,1.13,-2.6,57,-21,.99,2.1),(.12,-.02,-.21),INDIGO),
 Shot(135.46,.9,'loom','Passage','Wind in silk','R',(500,492),316,(-2100,920),(64,-14,1.02,1.4,-54,16,1.09,-2.1),(.33,-.09,.24),DUSK),
 Shot(151.86,.85,'aster','Full bloom','Unfolded corolla','L',(1422,480),322,(-595,1240),(-57,17,1.00,-1.55,57,-17,1.075,1.7),(.23,-.03,-.12),PEARL),
 Shot(172.47,1.72,'spindle','Coda','Rewound in silk','R',(503,495),289,(860,766),(-60,20,1.095,-2.0,37,-13,.975,1.0),(.10,.06,.32),NAVY)]
END=192.500
STARTS=[s.start for s in SHOTS]

def shot_at(t):return max(0,bisect_right(STARTS,t)-1)


def motif_pose(shot,t):
    """Rotate the sculpture in its own coordinates, before camera roll and zoom."""
    u=t-shot.start;tilt,yaw,roll=shot.rotor
    if shot.mesh in ('flower','aster'):
        return tilt+.095*sin(.30*u),yaw+.14*sin(.20*u),roll+u*.023
    if shot.mesh in ('moon','spindle','knot'):
        return tilt+.12*sin(u*.23),yaw+u*(.108 if shot.mesh=='moon' else .17),roll+.06*sin(.24*u)
    return tilt+.21*sin(.20*u),yaw+.36*sin(.15*u+.2),roll+.10*sin(.22*u)


class Camera:
    def __init__(self,t,score,energy,beat):
        i=shot_at(t); a=b=i; k=0.
        for n in (i,i+1):
            if 0<n<len(SHOTS):
                s=SHOTS[n];f=(t-s.start)/s.span+.5
                if 0<=f<=1:a,b,k=n-1,n,smoother(f);break
        self.stages=[(a,1.-k),(b,k)] if a!=b else [(i,1.)]; self.a=a;self.b=b;self.k=k
        ln=max(0,bisect_right([c.start for c in score.cues],t)-1);q=score.cues[ln]; old=(ln-1)%5; new=ln%5
        snap=ease((t-q.start)/.56); g=clamp((t-32)/2.)*clamp((175-t)/2.)
        cv=(-14,17,-8,21,-16); nudge=mix(cv[old],cv[new],snap)*g if t>=q.start else 0.
        def pose(j):
            s=SHOTS[j]; end=SHOTS[j+1].start if j+1<len(SHOTS) else END;u=clamp((t-s.start)/max(1.,end-s.start)); f=ease(u)
            if j==0:f=.68*ease(u*2.15)+.32*ease(u)
            x,y,z,r=[mix(s.move[k],s.move[k+4],f) for k in range(4)]
            return s.wall[0]+x+14*sin(t*.23+j)+nudge,s.wall[1]+y+11*cos(t*.26+j*.82),z+.011*sin(t*.31+j)+beat*.003, r*pi/180
        pa,pb=pose(a),pose(b); self.x,self.y,self.z,self.r=blend(pa,pb,k)
        if a!=b:
            arc=sin(pi*k); dx=SHOTS[b].wall[0]-SHOTS[a].wall[0];dy=SHOTS[b].wall[1]-SHOTS[a].wall[1];dist=hypot(dx,dy)
            self.x-=dy/dist*65*arc;self.y+=dx/dist*65*arc;self.z-=.16*arc;self.r+=(-1 if b%2 else 1)*.067*arc
        self.palette=tuple(blend(v,w,k) for v,w in zip(SHOTS[a].palette,SHOTS[b].palette))

    def view(self,j,depth=1.,text=False):
        wx,wy=SHOTS[j].wall;dx=(wx-self.x)*depth*self.z;dy=(wy-self.y)*depth*self.z
        if text:dx=max(-43.,min(43.,dx));dy=max(-23.,min(23.,dy))
        return View(960+dx,540+dy,1+(self.z-1)*depth,-self.r*depth)


def path_point(u,j):
    # A single silk thread runs from the outer margin to the plate and out of frame.
    s=SHOTS[j]; x=-120+2180*u
    y=735-165*sin(2*pi*(u-.12)) - 189*u+41*sin(4*pi*u+j*.38)
    if s.side=='R':x=1920-x
    return x,y
