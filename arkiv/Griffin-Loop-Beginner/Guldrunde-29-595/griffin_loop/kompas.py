"""Minimap orientation, marker position and the last unobstructed reading."""
from functools import lru_cache
from math import atan2, cos, sin, radians, degrees
import cv2 as cv
from .images import image, gray
from .fields import path_point

@lru_cache(None)
def north_icon():
    return cv.cvtColor(image("north.jpg")[540:555,122:137],cv.COLOR_BGR2GRAY)

@lru_cache(None)
def finish_north_icon():
    return cv.cvtColor(image("finish.jpg")[695:710,156:171],cv.COLOR_BGR2GRAY)
def primary(f):
    m=cv.cvtColor(f[533:716,7:315],cv.COLOR_BGR2GRAY)
    a=cv.matchTemplate(m,north_icon(),cv.TM_CCOEFF_NORMED)
    _,v,_,(x,y)=cv.minMaxLoc(a)
    x+=14;y+=540
    if .55<v<.67 and 152<=x<=174 and abs(y-702)<=1:
        alt=cv.matchTemplate(m,finish_north_icon(),cv.TM_CCOEFF_NORMED)
        _,score,_,(u,w)=cv.minMaxLoc(alt)
        if score>.83 and abs(x-u-14)<=1 and abs(y-w-540)<=1:v=score
    if v<.67 or min(abs(x-21),abs(x-299),abs(y-547),abs(y-701))>4:return None
    return (x-160,664-y,round(v,3))
def dots(f):
    g=f[538:711,12:310]
    m=cv.inRange(g,(0,0,158),(125,109,255))
    st,ce=cv.connectedComponentsWithStats(m)[2:]
    return sorted([(round(x)+12-160,664-round(y)-538) for (_,_,w,h,n),(x,y) in zip(st[1:],ce[1:]) if 9<=w<=20 and 9<=h<=20 and n>=78])
def rotation(pt,ang):
    u,v=pt
    a=radians(ang)
    return (round(u*cos(a)+v*sin(a),2),round(-u*sin(a)+v*cos(a),2))
def angle(point):
    return degrees(atan2(point[0],point[1]))
def delta(a,b):
    return (a-b+180)%360-180
def edge(p):
    return abs(p[0])>=134 or p[1]<=-32 or p[1]>=111

alternates = [gray(f[540:555,x:x+15]) for name,x in (("nord5.jpg",98),("hj1.jpg",108))
              if (f := image(name, optional=True)) is not None]

def north(f):
    detected = primary(f)
    if detected:
        return detected
    m = cv.cvtColor(f[533:716,7:315],cv.COLOR_BGR2GRAY)
    _,v,_,(x,y) = cv.minMaxLoc(cv.matchTemplate(m,north_icon(),cv.TM_CCOEFF_NORMED))
    if not alternates or not .55<=v<.67:
        return None
    _,score,_,(u,w) = max((cv.minMaxLoc(cv.matchTemplate(m,template,cv.TM_CCOEFF_NORMED))
                           for template in alternates),key=lambda v:v[1])
    if score<.84 or abs(u-x)>1 or abs(w-y)>1:
        return None
    x+=14
    y+=540
    if min(abs(x-21),abs(x-299),abs(y-547),abs(y-701))>3:
        return None
    return (x-160,664-y,round(score,3))


def get_pose(f):
    n,pt = north(f),path_point(f)
    if not n or not pt:
        return None
    h = -angle(n)
    return dict(n=list(n),p=list(pt),h=round(h,2),edge=edge(pt),
                world=None if edge(pt) else list(rotation(pt,h)))


def last_anchor(f):
    pts,n = dots(f),north(f)
    if len(pts)==1 and n and not edge(pts[0]):
        return list(rotation(pts[0],-angle(n)))
    return None
