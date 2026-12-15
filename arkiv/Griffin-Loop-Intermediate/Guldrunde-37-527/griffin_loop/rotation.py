"""Track the five circles on the arcade wheel using the Hook rotation model."""
from math import atan2, sin, cos, hypot, pi, tau
import numpy as np


def evolve(a,omega,ids,T,k=19.25,fric=.05):
    # Positive rotation is clockwise. Angles start from twelve o'clock.
    coef=sum(complex(cos(2*pi*q/5),sin(2*pi*q/5)) for q in ids)/len(ids)
    steps=max(1,int(abs(T)/.008+.99)); dt=T/steps
    for _ in range(steps):
        acc=k*(coef.real*sin(a)+coef.imag*cos(a))-fric*omega
        amid=a+.5*dt*omega
        omega+=dt*(k*(coef.real*sin(amid)+coef.imag*cos(amid))-fric*(omega+.5*dt*acc))
        a+=dt*(omega-.5*dt*acc)
    return a,omega

# Positions are numbered clockwise from the top of the arcade wheel.
ORDER=(0,1,4,3,2)
STEP=tau/5
def wrap(a):
    return (a+pi)%tau-pi

def locate(m,angle,offset=(0,-2),radius=43):
    """Match only observed red circles, using the HUD anchor as a rough center."""
    if not m:return None
    ax,ay,pts=m
    def assign(center,angle,radius):
        pairs={}
        for x,y in pts:
            z=complex(x,y)-center
            if abs(abs(z)-radius)>11:continue
            th=atan2(z.real,-z.imag)
            k=round((th-angle)/STEP)%5
            d=abs(wrap(th-angle-k*STEP))
            if d<.44 and (k not in pairs or pairs[k][0]>d):
                pairs[k]=(d,complex(x,y))
        return {k:z for k,(_,z) in pairs.items()}
    center=complex(*offset)
    if len(pts)==5:
        center=sum(complex(x,y) for x,y in pts)/5
        radius=sum(abs(complex(x,y)-center) for x,y in pts)/5
        if abs(center)>21 or not 30<=radius<=54:return None
    found=assign(center,angle,radius)
    if not found:return None
    if len(found)>1:
        w=[complex(sin(STEP*k),-cos(STEP*k)) for k in found]
        z=list(found.values())
        mw=sum(w)/len(w);mz=sum(z)/len(z)
        a=sum((u-mw).conjugate()*(v-mz) for u,v in zip(w,z))/sum(abs(u-mw)**2 for u in w)
        b=mz-a*mw
        if not (32<abs(a)<56 and abs(b)<18 and max(abs(a*u+b-v) for u,v in zip(w,z))<4.2):return None
        angle+=wrap(atan2(a.imag,a.real)-angle)
        center=b;radius=abs(a)
    else:
        k,v=next(iter(found.items()))
        rel=v-center
        angle+=wrap(atan2(rel.real,-rel.imag)-k*STEP-angle)
    return angle,(center.real,center.imag),radius,{k:(ax+z.real,ay+z.imag) for k,z in found.items()}

class Rotation:
    def __init__(self):
        self.last=None
        self.angle=self.omega=0.
        self.offset=(0,-2)
        self.radius=43.
        self.ids=ORDER
        self.speed=1.
        self.confirmed=0
        self.pending=None
        self.absent=0
        self.last_key=None
    def see(self,m,t,key):
        if not m or key==self.last_key:return
        self.last_key=key
        dt=(t-self.last)*self.speed if self.last is not None else 0
        if dt<0:return
        predicted,vel=evolve(self.angle,self.omega,self.ids,dt)
        obs=locate(m,predicted,self.offset,self.radius)
        if not obs:return
        now,off,r,spots=obs
        if not set(spots)<=set(self.ids):return
        k=self.ids[0]
        if len(spots)<len(self.ids):
            if k not in spots and self.pending is not None and set(spots)==set(self.ids[1:]):
                self.absent+=1
                if self.absent<2:return
                if self.last is not None:
                    dt1=max(0,min(dt,(self.pending+.212-self.last)*self.speed))
                    a1,w1=evolve(self.angle,self.omega,self.ids,dt1)
                    predicted,vel=evolve(a1,w1,self.ids[1:],dt-dt1)
                self.ids=self.ids[1:]
                self.pending=None
                self.absent=0
            else:return
        elif k in spots:
            self.absent=0
            if self.pending is not None:
                if t-self.pending<.805 or hypot(self.offset[0]-off[0],self.offset[1]-off[1])>3.1:return
                self.pending=None
        diff=wrap(now-predicted)
        if abs(diff)>.46:return
        self.angle=now
        self.omega=0. if len(self.ids)>=4 else vel+np.clip(.18*diff/max(dt,.035),-.4,.4)
        self.offset=off
        self.radius=r
        self.last=t
        self.confirmed=5-len(self.ids)
        return spots.get(self.ids[0])
    def delta(self,spot,seconds):
        a,_=evolve(self.angle,self.omega,self.ids,seconds*self.speed)
        t0=self.angle+STEP*self.ids[0]
        t1=a+STEP*self.ids[0]
        return round(spot[0]-640+self.radius*(sin(t1)-sin(t0))),round(spot[1]-360+self.radius*(cos(t0)-cos(t1)))
