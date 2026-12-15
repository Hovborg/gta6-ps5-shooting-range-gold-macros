"""Mål vinkel og fart i spillets hjul. Vinkler fra lodret ned mod højre."""
from math import sin,cos,pi,hypot,atan2
def frem(a,w,dt,k=19.25,tab=.05):
    n=max(1,int(abs(dt)*96+.5))
    h=dt/n
    for _ in range(n):
        v=w-(k*sin(a)+tab*w)*h*.5
        w-=(k*sin(a+w*h*.5)+tab*v)*h
        a+=h*v
    return a,w
def vinkler(pts):
    return [atan2(u,v) for u,v in pts]
def maaling(pts):
    n=len(pts)
    if n==1 and 31<hypot(*pts[0])<43:return 1.,vinkler(pts)[0]
    if n==2:
        (x,y),(a,b)=pts
        d=hypot(a-x,b-y)
        if abs(d-45)<5:c=cos(pi/5)
        elif abs(d-72)<5:c=cos(2*pi/5)
        else:return
        if not (31<hypot(x,y)<44 and 31<hypot(a,b)<44):return
        return c,atan2(x+a,y+b)
def state_fit(seq,k,damp):
    """Et kort tidsvindue. Udled fart fra tidligere position og tyngdeled."""
    t,a=seq[-1]
    obs=[]
    for ti,ai in seq[:-1]:
        dt=t-ti
        if not .045<dt<.46:continue
        w=(a-ai)/dt
        for _ in range(3):
            b,_=frem(a,w,-dt,k,damp)
            w+=(b-ai)/dt
        if abs(w)<9:obs.append(w)
    if not obs:return
    obs.sort()
    return a,(obs[len(obs)//2]+obs[(len(obs)-1)//2])*.5
