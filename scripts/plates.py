"""Original parametric copperplates: every visible strand is a 3-D polyline, not stock art."""
import numpy as np

PI=np.pi; TAU=2*PI
S,C=np.sin,np.cos


class Plate:
    def __init__(self): self.parts=[]
    def thread(self, points, ink=0, width=1.55, strength=1., seed=0.):
        p=np.asarray(points,dtype='f4'); n=len(p)-1
        a=np.zeros((n,11),'f4'); a[:,:3]=p[:-1]; a[:,3:6]=p[1:]
        a[:,6:10]=[ink,width,strength,seed]; a[:,10]=np.linspace(0,1,n)
        self.parts.append(a)
    def finish(self): return np.ascontiguousarray(np.vstack(self.parts),dtype='f4')


def xyz(x,y,z): return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def unit(v): return v/np.maximum(1e-8,np.linalg.norm(v,axis=-1,keepdims=True))


def spindle():
    m=Plate(); u=np.linspace(.002,.998,146); y=(u-.5)*2.12
    def radius(v): return .69*np.maximum(0,S(PI*v))**.68*(1+.065*C(4*PI*v))
    r=radius(u)
    for hand,n in [(1,39),(-1,27)]:
        for j in range(n):
            a=TAU*(j/n+hand*(u*.66+.055*S(TAU*u)))
            m.thread(xyz(r*C(a),y,r*S(a)),0 if hand==1 else 1,1.65 if hand==1 else 1.35,.96,j*.23)
    v=np.linspace(.012,.988,2300); a=TAU*(v*32+.06*S(TAU*v)); r=radius(v)+.009
    m.thread(xyz(r*C(a),(v-.5)*2.12,r*S(a)),3,1.65,.86)
    for j in range(3):
        a=TAU*(u*.85+j*.009-.15); rr=radius(u)+.022
        m.thread(xyz(rr*C(a),y,rr*S(a)),2,2.8 if j==0 else 1.45,1,j*.07)
    a=np.linspace(0,TAU,100)
    for sign in [-1,1]:
        m.thread(xyz(0,np.array([sign*.99,sign*1.37]),0),3,3)
        for k in range(3):
            rr=.096-k*.022;m.thread(xyz(rr*C(a),sign*(1.08+k*.043),rr*S(a)),3,1.8,.95)
    return m.finish()


def moon():
    m=Plate(); a=np.linspace(0,TAU,157)
    # Engraved parallels, deflected near one side like a lunar terminator.
    for j,v in enumerate(np.linspace(-1.51,1.51,68)):
        lat=v+.053*S(a*2+v*3)*C(v)**2+.024*S(a*4-2*v)*C(v)**2; r=1+.008*S(a*3+v*4)
        m.thread(xyz(r*C(lat)*C(a),r*S(lat),r*C(lat)*S(a)),0,1.85,.98,j*.11)
    u=np.linspace(-PI/2,PI/2,84)
    for j in range(0,29):
        b=j/29*TAU+.095*S(u*3); m.thread(xyz(C(u)*C(b),S(u),C(u)*S(b)),1,1.05,.72,j*.07)
    for j,(rad,amp) in enumerate([(1.18,.27),(1.225,.29),(1.12,-.66)]):
        m.thread(xyz(rad*C(a),amp*S(a)+.14*C(a),rad*.84*S(a)),2 if j==0 else 3,2.8 if j==0 else 1.4,.96)
    return m.finish()


def loom():
    m=Plate(); a=np.linspace(-1,1,121)
    def form(x,v): return xyz(1.2*x+.10*S(v*2.7+x),.68*v+.18*S(3*x-1.9*v)+.13*C(x*2.3+v),.46*S(2.8*x+2*v)+.22*C(4.1*x-v)+.13*v*v)
    for j,v in enumerate(np.linspace(-1,1,65)):
        m.thread(form(a,v),2 if j in (7,8,34) else (3 if j%9==0 else 0),2.4 if j in (7,34) else 1.55,.95,j*.043)
    for j,v in enumerate(np.linspace(-1,1,41)):
        m.thread(form(v,a),1 if j%5 else 3,1.25,.80,j*.073)
    for v in [-1,1]:m.thread(form(a,v),2,2.6)
    return m.finish()


def flower(full=False):
    m=Plate(); u=np.linspace(.002,1,93)
    for layer,(count,rad,rot) in enumerate([(10 if full else 8,1.02,.07),(9 if full else 7,.71,.37),(7,.405,-.13)]):
        for j in range(count):
            base=j/count*TAU+rot; asym=1+.07*S(j*3.1+.9)
            for k,v in enumerate(np.linspace(-1,1,13 if full else 10)):
                theta=base+(.45 if full else .38)*u + .16*S(PI*u) + v*(2.69/count)*S(PI*u)**.68
                r=(.055+rad*u)*asym*(1-.055*abs(v)*S(PI*u)); h=.18*S(PI*u)-.28*u*u + .15*v*v*S(PI*u)+layer*.125+.08*S(2*base)*u
                if full: h+=.115*S(TAU*u+.6*base)*u
                kind=2 if (k==0 or (k==6 and j%3==0)) else (3 if k%5==0 else 0)
                m.thread(xyz(r*C(theta),r*S(theta),h),kind,2.15 if k in (0,6) else 1.45,.90,.11*j+.08*k)
    a=np.linspace(0,12*TAU,570); r=.009+.13*a/a[-1]
    m.thread(xyz(r*C(a),r*S(a),.49-.10*r),3,2.3,1)
    return m.finish()


def wave():
    m=Plate(); x=np.linspace(-1,1,136)
    def geo(x,y):
        r=np.sqrt((x-.23)**2+(y+.12)**2); h=.34*np.exp(-1.7*r*r)*C(r*7.1-.55)+.15*S(3*x-2*y)+.145*y*y
        return xyz(1.26*x,.84*y-h*.69,h+.25*y)
    for j,y in enumerate(np.linspace(-.97,.97,83)):
        span=np.sqrt(max(.02,1-y*y))**.72
        m.thread(geo(x*span,y),2 if j in (31,32) else (3 if j%14==0 else 0),2.7 if j==31 else 1.6,.99,.07*j)
    for j,z in enumerate(np.linspace(-.94,.94,31)):
        m.thread(geo(z,x*np.sqrt(1-z*z)),1,1.1,.61,.11*j)
    return m.finish()


def knot():
    m=Plate(); a=np.linspace(0,TAU,325)
    def spine(a): return xyz((.62+.29*C(3*a))*C(2*a),(.62+.29*C(3*a))*S(2*a),.43*S(3*a))
    center=spine(a); t=unit(spine(a+.001)-spine(a-.001)); n=unit(np.cross(t,np.array([.13,.07,1.]))); b=np.cross(t,n)
    for j in range(41):
        p=TAU*j/41+3*a; strand=center+.139*(n*C(p)[:,None]+b*S(p)[:,None]); m.thread(strand,2 if j in (3,4,17) else (3 if j%7==0 else 0),2.45 if j in (3,17) else 1.55,.98,.13*j)
    return m.finish()


def eye():
    m=Plate(); a=np.linspace(0,TAU,182)
    for j,v in enumerate(np.linspace(-1,1,52)):
        x=(1+.09*v)*C(a)+.09*S(2*a+v); y=(.18+.14*v)*S(a)+.50*S(2*a+.94*v); z=.36*C(2*a+.35)+v*.16
        m.thread(xyz(x,y,z),2 if j in (0,17,51) else (3 if j%8==0 else 0),1.65 if j%8 else 2.4,.98,j*.1)
    return m.finish()


def ribbon():
    m=Plate(); a=np.linspace(0,TAU,250)
    def f(t,v):
        r=.72+.32*v*C(t*.5)+.068*S(3*t); return xyz(r*C(t),r*S(t)*.85+.29*S(2*t),.46*v*S(t*.5)+.24*C(2*t+.8))
    for j,v in enumerate(np.linspace(-1,1,63)):
        m.thread(f(a,v),2 if j in (0,1,30,62) else (3 if j%9==0 else 0),2.6 if j in (0,62) else 1.65,.98,j*.086)
    for t in np.linspace(0,TAU,42): m.thread(f(t,np.linspace(-1,1,30)),1,1.2,.76)
    return m.finish()


GENERATORS={'spindle':spindle,'moon':moon,'loom':loom,'flower':flower,'wave':wave,'knot':knot,'eye':eye,'ribbon':ribbon,'aster':lambda:flower(True)}
