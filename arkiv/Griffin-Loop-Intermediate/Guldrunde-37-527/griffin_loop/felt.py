"""Spillets bonusfelter og grupper på det lille kort."""
import cv2 as cv,numpy as np
from .images import image
from math import hypot,dist
from .fields import cues
from functools import lru_cache
def base():
    return image("intermediate-field.jpg")
@lru_cache(None)
def prepare_fields():
    img=cv.cvtColor(base(),cv.COLOR_BGR2GRAY)
    pattern=img[184:263,576:639]
    return [(cv.resize(pattern,(2*round(31*r)+1,2*round(39*r)+1)),r) for r in (.33,.39,.45,.51,.57,.64,.71,.79,.87,.94,1.,1.08,1.16,1.26,1.38)]
@lru_cache(None)
def board_patterns():
    f=image("intermediate-board.jpg", mono=True)
    pattern=f[271:350,700:757]
    return [(cv.resize(pattern,(2*round(28*r)+1,2*round(39*r)+1)),round(124*r)) for r in (.53,.59,.65,.71,.76,.81,.86,.91,.96,1.,1.05,1.10,1.16,1.22,1.29,1.38,1.46,1.56,1.67)]
def board(f):
    g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
    out=[]
    for x,y in cues(f):
        if not (64<x<1216 and 54<=y<440):continue
        best=(.48,x,y+118)
        for t,off in board_patterns():
            h,w=t.shape
            x0=x-w//2-8
            y0=y+off-h//2-round(off*.115)-4
            region=g[y0:y0+h+round(off*.23)+8,x0:x0+w+16]
            if region.shape[0]<h:continue
            _,sc,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(region,t,cv.TM_CCOEFF_NORMED))
            if sc>best[0]:
                a,b=x0+u+w//2,y0+v+h//2
                patch=f[b-6:b+7,a-5:a+6].astype(np.int16)
                if sc>.71 or np.count_nonzero(patch[:,:,2]-patch[:,:,1]>14)>=10:best=round(sc,3),a,b
        if best[0]<=.53 and 260<x<982 and 106<y<355:
            for t,off in board_patterns()[3:13]:
                h,w=t.shape
                y0=y+off-h//2-round(off*.115)-4
                x0=x-w//2-6
                for a0,b0 in ((0,w//2+9),(w//2-9,w)):
                    region=g[y0:y0+h+round(off*.23)+8,x0+a0:x0+b0+12]
                    _,sc,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(region,t[:,a0:b0],cv.TM_CCOEFF_NORMED))
                    if sc>max(.61,best[0]):
                        a,b=x0+u+w//2,y0+v+h//2
                        patch=f[b-7:b+8,a-6:a+7].astype(np.int16)
                        if np.count_nonzero(patch[:,:,2]-patch[:,:,1]>14)>=13:best=round(sc,3),a,b
        if best[0]<=.53 and 150<x<1090 and 80<y<355:
            for t,off in board_patterns()[3:13]:
                h,w=t.shape
                y0=y+off-h//2-round(off*.115)-4
                x0=x-w//2-6
                region=g[y0:y0+h+round(off*.23)+8,x0:x0+w+12]
                _,sc,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(cv.subtract(region,cv.GaussianBlur(region,(11,11),3)),cv.subtract(t,cv.GaussianBlur(t,(11,11),3)),cv.TM_CCOEFF_NORMED))
                a,b=x0+u+w//2,y0+v+h//2
                patch=f[b-6:b+7,a-5:a+6].astype(np.int16)
                if sc>.33 and sc+.21>best[0] and np.count_nonzero(patch[:,:,2]-patch[:,:,1]>13)>=24:
                    best=round(sc+.21,3),a,b
        if best[0]>.53:out.append(best)
    return sorted(out,key=lambda v:v[1])
@lru_cache(None)
def side7():
    return image("intermediate-side.jpg", mono=True)[318:394,594:633]
def delvis(f,marks):
    from .hjul import anchors
    if len(marks)!=1 or not 40<=marks[0][1]<=59:return None
    around=[(u,v) for u,v in anchors(f) if 430<u<865 and 164<v<278 and abs(u-640-(marks[0][0]-9)*8.55)<104]
    if len(around)!=1:return None
    u,v=around[0]
    target=round(v+6550/marks[0][1])
    region=cv.cvtColor(f[target-66:target+66,u-70:u+13],cv.COLOR_BGR2GRAY)
    peak=cv.minMaxLoc(cv.matchTemplate(region,side7(),cv.TM_CCOEFF_NORMED))
    x,y=peak[3]
    if peak[1]>.62 and abs(x-27)<13:
        return round(peak[1],3),u-27+x,target-28+y
    if 44<=marks[0][1]<=54 and abs(target-360)<31:return .58,u,target
def vertical_edges(t):
    return cv.convertScaleAbs(cv.Sobel(t,cv.CV_32F,1,0,ksize=3))
@lru_cache(None)
def edge_fields():
    return [(vertical_edges(t),s) for t,s in prepare_fields()[6:]]
def sun(f,est,err=108):
    x0=max(50,round(est-err-45))
    x1=min(1230,round(est+err+45))
    if x1-x0<100:return []
    g=vertical_edges(cv.cvtColor(f[100:550,x0:x1],cv.COLOR_BGR2GRAY))
    best=(.425,0,0)
    for t,s in edge_fields():
        h,w=t.shape
        _,sc,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(g,t,cv.TM_CCOEFF_NORMED))
        a,b=x0+u+w//2,100+v+h//2
        if sc<=best[0] or abs(a-est)>err:continue
        c=f[b-7:b+8,a-5:a+6].astype(np.int16)
        if np.count_nonzero(c[:,:,2]-c[:,:,1]>15)>=11:
            best=round(sc,3),a,b
    return [best] if best[1] else []
def cards(f,site=1):
    top=68
    g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
    b,v,r=cv.split(f[top:555,44:1236])
    m=cv.inRange(cv.subtract(r,cv.max(v,b)),23,255)
    m=cv.morphologyEx(m,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    pts=[]
    for (_,_,w,h,n),(a,d) in zip(st[1:],ce[1:]):
        if 11<n<780 and 3<=w<=26 and .25<w/h<=1.35 and 5<=h<=38:
            x,y=round(a)+44,round(d)+top
            if (site==1 and h<10) or (n/(w*h)<.36):continue
            if max(np.mean(g[y-1:y+2,x+int(w*.56)+2:x+int(w*.56)+6]),np.mean(g[y-1:y+2,x-int(w*.56)-5:x-int(w*.56)-1])) < g[y,x]+10.:continue
            best=(.56,x,y)
            for pat,s in prepare_fields():
                if s*11>h or s*32<h or s*6>w or s*22<w:continue
                h0,w0=pat.shape
                y0,x0=y-h0//2-4,x-w0//2-4
                _,sc,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(g[y0:y0+h0+8,x0:x0+w0+8],pat,cv.TM_CCOEFF_NORMED))
                if sc>best[0]:best=round(sc,3),x+u-4,y+v-4
            if best[0]>.56:pts.append(best)
    return sorted(pts,key=lambda v:v[1])
