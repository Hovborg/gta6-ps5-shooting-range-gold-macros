from ui import *
import math,time
import functools
from statistics import median
root=ROOT/'work/ranch'
@functools.lru_cache(maxsize=60)
def read(n):
    return cv.cvtColor(cv.imread(str(root/(n+'.png'))),cv.COLOR_BGR2GRAY)
def part(a,box):
    x,y,x2,y2=box
    return a[y:y2,x:x2]
def gray(a):return cv.cvtColor(a,cv.COLOR_BGR2GRAY)
match=normscore

def locate_on_ranch(a,b,box,cx=120,cy=150):
    x,y,x2,y2=box
    x0=max(0,x-cx)
    y0=max(0,y-cy)
    origin=part(b,box)
    area=a[y0:y2+cy,x0:x2+cx]
    m=cv.minMaxLoc(cv.matchTemplate(area,origin,cv.TM_CCOEFF_NORMED))
    return m[3][0]+x0-x,m[3][1]+y0-y,round(m[1],3)
views_home=[read(n) for n in ('ty2a','vl2a','vo2a','vv2a','wd1before','we2before')]
def salon_home(g):
    out=[]
    for box in [(556,209,636,275),(681,219,766,273),(445,206,513,270),(656,182,698,212)]:
        dx,dy,c=max([locate_on_ranch(g,r,box,298,85) for r in views_home],key=lambda t:t[2])
        out.append((dx,dy,c))
    if out[1][2]>.81 and abs(out[0][0]-out[1][0])>16:
        dx,dy,_=out[1]
        box=(556,209,636,275)
        choices=[]
        for r in views_home:
            field=g[209+dy-18:275+dy+18,556+dx-18:636+dx+18]
            m=cv.minMaxLoc(cv.matchTemplate(field,part(r,box),cv.TM_CCOEFF_NORMED))
            choices.append((dx+m[3][0]-18,dy+m[3][1]-18,round(m[1],3)))
        out[0]=max(choices,key=lambda p:p[2])
    return out


wides=['ty2a','vl2a','vp2a','wd1before','we2before','wdafter','vv2a']
homeplates=[read(n) for n in wides]
homeplates.append(cv.imread(str(BASE/'235401_round100/setup1.png'),0))
homeplates.append(cv.imread(str(BASE/'000620_round100/go.png'),0))
for n in ('home4','225040_stages100/4a','225121_stages100/home1_1','230454_play100/home1_1','rehome13','rehome16'):
    evening=cv.imread(str(BASE/(n+'.png')),0)
    if evening is not None:
        views_home.append(evening)
        homeplates.append(evening)
def four(g):
    boxes=[(664,486,708,536),(365,485,411,540),(657,177,692,213)]
    out=[]
    for box in boxes:
        out.append(max((locate_on_ranch(g,r,box,159,47) for r in homeplates),key=lambda q:q[2]))
    return out

initial=[read(n) for n in ('ty0b','vg0b','wk0b','wl0bonus')]
def bench_pair(g):
    return [max((locate_on_ranch(g,r,box,8,8) for r in homeplates),key=lambda q:q[2]) for box in [(664,486,708,536),(365,485,411,540)]]
