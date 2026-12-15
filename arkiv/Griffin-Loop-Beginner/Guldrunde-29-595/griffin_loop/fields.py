"""HUD markers and per-station matches at 1280 × 720."""
from functools import lru_cache
import cv2 as cv
import numpy as np
from .images import image

CROP={1:(629,359,176),2:(663,357,117),4:(525,360,142),5:(886,357,107),7:(789,341,98)}
@lru_cache(None)
def arrow():
    return image("04.jpg", mono=True)[211:225,515:534]
def cues(f):
    b,g,r=cv.split(f[54:565,45:1235])
    m=cv.inRange(cv.subtract(r,cv.max(g,b)),52,255)
    m=cv.morphologyEx(m,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    result=[]
    for (a,b,w,h,n),(x,y) in zip(st[1:],ce[1:]):
        if 9<=w<=20 and 4<=h<=12 and 19<=n<=143 and w/h>=1.38:
            u,v=int(round(x))+45,int(round(y))+54
            roi=cv.subtract(f[v-9:v+10,u-12:u+13,2],f[v-9:v+10,u-12:u+13,1])
            if cv.minMaxLoc(cv.matchTemplate(roi,arrow(),cv.TM_CCOEFF_NORMED))[1]>.58:
                result.append((u,v))
    return sorted(result)
@lru_cache(None)
def centers(site):
    x,y,height=CROP[site]
    f=image(f"{site:02}.jpg", mono=True)
    k=height/117
    tile=f[y-round(42*k):y+round(39*k)+1,x-round(26*k):x+round(26*k)+1]
    if site==1:
        f=image("01b.jpg", mono=True)
        tile=f[178:300,908:986]
    result=[]
    for r in (.64,.77,.88,1.,1.14,1.3,1.5):
        h=round(39*k*r)
        w=round(25*k*r)
        tmpl=cv.resize(tile,(2*w+1,2*h+1))
        result.append((cv.resize(tmpl,(w+1,h+1)),w,h))
    return result
def full_card(f,site):
    g=cv.resize(cv.cvtColor(f[70:553,32:1248],cv.COLOR_BGR2GRAY),(608,242))
    items=[]
    for tmpl,w,h in centers(site):
        m=cv.matchTemplate(g,tmpl,cv.TM_CCOEFF_NORMED)
        for k in range(4):
            _,v,_,(x,y)=cv.minMaxLoc(m)
            if v<.59:break
            items.append((round(v,3),x*2+32+w,y*2+70+h+round(.037*h)))
            m[max(0,y-h//2):y+h//2,max(x-w//2,0):x+w//2]=0
    wins=[]
    for v,x,y in sorted(items,reverse=True):
        if all(abs(x-u)>29 or abs(y-z)>29 for _,u,z in wins):wins.append((v,x,y))
    return wins
def path_point(f):
    # Edge markers extend past the map. Read the whole icon but keep its
    # centre inside the map. A pinned marker gives direction, not distance.
    # Even padding preserves the previous rounding for interior markers.
    padding=12
    x0,y0=22-padding,549-padding
    m=cv.inRange(f[y0:701+padding,x0:298+padding],(98,49,188),(229,175,255))
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    pts=[]
    for (_,_,w,h,n),(u,v) in zip(st[1:],ce[1:]):
        if not (6<=w<=21 and 6<=h<=21 and n>=38):
            continue
        x,y=x0+round(u),y0+round(v)
        if 20<=x<=300 and 546<=y<=702:
            pts.append((x-160,664-y))
    return pts[0] if len(pts)==1 else None
def stick(dx,dy,vertical=2.32):
    sx=dx if abs(dx)>3 else 0
    sy=dy*vertical if abs(dy)>3 else 0
    mag=float(np.hypot(sx,sy))
    if mag<1:return 0.,0.,0.
    if mag<73:
        t=.1
        a=max(.30,.9*(mag/87)**.306)
    elif mag<115:
        t=.128
        a=min(.955,.924*(mag/112)**.30)
    else:
        t=min(.44,.127+(mag-110)*.000525)
        a=.935
    return sx*a/mag,sy*a/mag,t

REF={1:(629,267,80),2:(663,295,55),4:(525,286,68),5:(886,300,50),7:(789,291,48)}
@lru_cache(None)
def cutouts(site):
    x,y,extent=REF[site]
    f=image(f"{site:02}.jpg", mono=True)
    w=round(extent*.38)
    tile=f[y-w:y+w+1,x-w:x+w+1]
    result=[]
    for r in (.53,.61,.7,.79,.87,.94,1.,1.08,1.16,1.26,1.38,1.55,1.76):
        n=round(w*r)
        result.append((cv.resize(tile,(2*n+1,2*n+1)),round(extent*r)))
    return result
def reddish(f,x,y,s):
    b,g,r=np.median(f[y-3:y+4,x-3:x+4,:],axis=(0,1))
    return (r>g+13 and r>b+8 and r>33) or (s>.80 and r>g+5 and r>b-5 and r>24)
def upper(f,site):
    coords=cues(f)
    if not coords and site==1:
        coords=[(x,y-174) for s,x,y in full_card(f,site) if s>.56]
        # Both red fields align in the first local view of the pair.
        # Only nominate the mirrored region and require the template to confirm it.
        if len(coords)==1 and coords[0][0]<530 and coords[0][1]<113:
            x,y=coords[0]
            coords.append((x+642,y))
    g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
    out=[]
    for x,y in coords:
        if not (65<=x<=1215 and -5<=y<=475):continue
        best=(0.,x,y)
        for t,off in cutouts(site):
            h=t.shape[0]//2
            left=x-h-10
            if left<0 or x+h+11>=1280:continue
            u=max(0,y+round(off*.84)-h-5);v=min(720,y+round(off*1.16)+h+6)
            if v-u<2*h+1:continue
            crop=g[u:v,left:x+h+11]
            _,s,_,(a,b)=cv.minMaxLoc(cv.matchTemplate(crop,t,cv.TM_CCOEFF_NORMED))
            px,py=left+a+h,u+b+h
            if s>best[0] and reddish(f,px,py,s):best=round(s,3),px,py
        if best[0]>.64:out.append(best)
        elif 60<y<369:
            if site==4:off=54 if any(y+11<t<y+43 for _,t in coords) else 68
            else:off=REF[site][-1]
            out.append((.4,x,y+off))
    return out

def clusters(f):
    m=cv.inRange(f[538:711,12:310],(0,0,158),(125,109,255))
    inner=(cv.distanceTransform(m,cv.DIST_L2,5)>4.4).astype('uint8')
    st,ce=cv.connectedComponentsWithStats(inner)[2:]
    return sorted([(round(x)-148,126-round(y)) for (_,_,w,h,n),(x,y) in zip(st[1:],ce[1:]) if 2<=w<=9 and 2<=h<=9 and 3<=n<=55])
