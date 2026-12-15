"""De fem røde cirkler i PS5-minispillet. Genbrug Hook-modellens vinkelberegning."""
import cv2 as cv
from .images import image
import numpy as np
from math import hypot,dist
from .runde import Lost
from .post import camera
from .kontrol import active,north,clusters,cues,angle,closed,safe_hud
from .rotation import Rotation
from .pendul import frem,state_fit
from functools import lru_cache
@lru_cache(None)
def refs():
    digits = [image(f"intermediate-{n}.jpg", mono=True)[568:585,1238:1248]
              for n in range(8)]
    if any(np.ptp(x) < 10 for x in digits) or len({x.tobytes() for x in digits}) != 8:
        raise ValueError("Check the Bullseyes digits 0 through 7")
    return digits
def score(f):
    region=cv.cvtColor(f[562:591,1233:1253],cv.COLOR_BGR2GRAY)
    sims=sorted((cv.minMaxLoc(cv.matchTemplate(region,t,cv.TM_CCOEFF_NORMED))[1],n) for n,t in enumerate(refs()))
    if sims[-1][0]>.82 and sims[-1][0]-sims[-2][0]>.047:return sims[-1][1]
def gauge(f):
    for y in (30,50,64,47,81):
        b,g,r=f[y-3:y+4,44:198].astype(np.int16).transpose(2,0,1)
        track=(b>95)&(b-r>15)&(r>g-6)
        if np.mean(track)<.85 or np.mean(track[:,:10])<.77:continue
        fill=((b>198)&(b-r>41)&(r>g+9)&(g>95)).sum(axis=0)>=4
        if fill.sum()>=150 and np.all(fill[-4:]) and np.median(b[:,-2:])>222:return 100
        return min(99,round(100*fill.sum()/len(fill)))
from .fields import arrow
def anchors(f):
    b,g,r=cv.split(f[165:397,474:806])
    m=cv.subtract(r,g)
    probe=arrow()
    _,sc,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(m,probe,cv.TM_CCOEFF_NORMED))
    if sc>.67 and m[y:y+14,x:x+19].max()>50:
        return [(474+x+9,165+y+7)]
    return cues(f)
def read(f,expect=640):
    result=[]
    for x,y in anchors(f):
        if abs(x-expect)>155 or not (85<x<1195 and 170<y<369):continue
        y+=63
        b,g,r=cv.split(f[y-56:y+57,x-56:x+57].astype(np.int16))
        for t in (64,48,35,83,27):
            m=((r-g>t)&(r-b>t-10)&(g-b<83)&((r-g>45)|(g-b<21))).astype('uint8')
            _,_,st,ce=cv.connectedComponentsWithStats(m)
            pts=[]
            for (_,_,w,h,n),(a,d) in zip(st[1:],ce[1:]):
                u,v=a-56,d-56
                if 48<=n<=490 and 9<=w<=26 and 9<=h<=25 and .55<w/h<1.6 and 28<hypot(u,v)<48:
                    pts.append((round(float(u),2),round(float(v),2)))
            if 1<=len(pts)<=5:
                score=sum(12-.66*abs(hypot(a,d)-38) for a,d in pts)+.12*t-abs(x-expect)*.025
                result.append((score,x,y,pts))
    if result:return max(result)[1:]
# Skeln farven på hjulet fra faldende cirkler og fra hvid bonustekst.
theta=np.arange(-180,180)*np.pi/180.
rx,ry=np.rint(55+38*np.sin(theta)).astype(int),np.rint(57+38*np.cos(theta)).astype(int)
def rim(f,ref=640):
    for x,y in sorted(anchors(f),key=lambda p:abs(p[0]-ref)):
        if abs(x-ref)>135 or not 165<y<393:continue
        y+=63
        b,g,r=cv.split(f[y-55:y+56,x-55:x+56].astype('float32'))
        m=np.clip(np.minimum(r-g-18,r-b-25)/38,0,1)
        z=cv.blur(m,(11,11))[ry,rx]
        pts=[]
        for _ in range(5):
            k=int(z.argmax())
            if z[k]<.215:break
            pts.append((int(rx[k]-55),int(ry[k]-55)))
            z[(np.arange(k-31,k+32))%360]=0
        if pts:return x,y,pts
def switch(io):
    io.check()
    io.pad.press('l3')
    io.log('+l3')
    try:
        io.pad.press('r3')
        io.log('+r3')
        try:io.sleep(.082)
        finally:io.pad.release('r3');io.log('-r3')
    finally:io.pad.release('l3');io.log('-l3')
def spin(g,f):
    io=g.io
    state=Rotation()
    slow=None
    start=io.now()
    tries=0
    count=0
    after=io.last
    expected=640
    recent=[]
    finalfire=-10
    single=False
    third=None
    fourth=None
    since=0
    press_at=-99
    prev_score=0
    top=-999
    before=[]
    deadline = start + 20
    while io.now() < deadline:
        f=io.frame(after)
        after=io.last+.014
        count+=1
        dots=clusters(f)
        if not (safe_hud(f) and north(f)):continue
        if dots and all(y<=70 for x,y in dots) and ((state.pending is not None and state.confirmed>=4) or finalfire>0):
            io.log('hjul_faerdigt',tries)
            io.mark('fem',f)
            if slow and gauge(f) and gauge(f)>6:switch(io)
            return io.frame(io.now()+.29)
        points=score(f)
        if points is not None and 2<=points<=7 and points>prev_score:
            prev_score=points
            io.log('bonus',points)
        m=read(f,640)
        if m and not (206<m[1]<468 and abs(m[0]-640)<157):m=None
        t=io.last
        power=gauge(f)
        if count%3==1:io.mark('ring',f)
        if slow and (t-slow>7.23 or (power!=None and power<4)):
            slow=None
            state=Rotation()
            third=fourth=None
            recent=[]
            single=False
            start=t
            after=t+.48
            continue
        if not slow and t-start>10:break
        if not slow and prev_score==2 and top<0 and m and len(m[2])==5:
            tx,ty,pts=m
            u,v=min(pts,key=lambda p:p[1])
            if abs(u)<7 and -46<v<-32:
                dx,dy=tx+u-640,ty+v-360
                if hypot(dx,dy)<=7.9:
                    io.mark('topnormal',f)
                    io.log('ringtryk',0,dx,dy)
                    top=io.now()
                    after=io.pulse('r2',.07)+.19
                else:
                    cmd=camera(1,dx*.95,dy*.754)
                    if cmd:after=io.pulse(*cmd)+.188
                continue
        if not slow and top>0 and prev_score<=3:
            if prev_score==2:
                if t-top>.66:top=-999
                continue
            if prev_score==3 and power is not None and power>=46:
                state=Rotation()
                state.ids=(1,4,3,2)
                state.confirmed=1
                state.radius=38.
                state.offset=(0,1.8)
                state.speed=.16
                switch(io)
                slow=t
                after=io.now()+.16
                continue
        if slow and t-press_at<.47:continue
        if slow and t-press_at>.81 and 2<=prev_score<7 and state.confirmed>prev_score-2:
            io.log('mangler',prev_score)
            state.ids=(0,1,4,3,2)[prev_score-2:]
            state.pending=None
            state.confirmed=prev_score-2
            if prev_score<6:fourth=None
            if prev_score<5:third=None
            finalfire=-10
            single=False
        if prev_score==5 and not slow and m and len(m[2])==2 and 65<dist(*m[2])<79:
            x,y,pts=m
            if not before or t-before[-1][0]>.25:before=[]
            a=np.arctan2(sum(u for u,v in pts),sum(v for u,v in pts))
            before.append((t,a))
            before=[q for q in before if t-q[0]<.16]
            if t-before[0][0]<.058:continue
            velocity=(a-before[0][1])/(t-before[0][0])
            _,velocity=state_fit(before,6.29,.052) or (a,velocity)
            z=frem(a,velocity,.18,6.29,.052)[0]-1.257
            dx,dy=x+38*np.sin(z)-640,y+38*np.cos(z)-360
            if hypot(dx,dy)<8.6 and t-press_at>.65:
                io.log('ringtryk',3,dx,dy)
                state.pending=press_at=fourth=t
                state.ids=(3,2)
                state.confirmed=3
                after=io.pulse('r2',.07)+.39
            elif hypot(x-676,y-349)>6:
                cmd=camera(1,x-676,y-349)
                if cmd:after=io.pulse(*cmd)+.176
            continue
        if slow and state.ids[0] in (0,1,4) and not third:
            raw=rim(f)
            if raw and len(raw[2])>=2:
                x,y,pts=raw
                if not 255<y<435 or abs(x-640)>118:continue
                k=state.ids[0]
                u,v={0:(0,-38),1:(36,-12),4:(-37,-10)}[k]
                if k==4:v+=min(16,(t-since)*8)
                match=min(pts,key=lambda p:dist(p,(u,v)))
                if dist(match,(u,v))<11:
                    u,v=match
                elif dist(match,(u,v))>22 and len(pts)<3:continue
                dx,dy=x+u-640,y+v-360
                if k==4:dy+=2
                io.log('fokus',k,power,dx,dy,raw)
                if hypot(dx,dy)<=(6.1 if k in (1,4) else 8.3):
                    if t-press_at<1.311:continue
                    press_at=t
                    io.log('ringtryk',k,dx,dy)
                    io.mark('fokus',f)
                    tries+=1
                    state.ids=state.ids[1:]
                    state.confirmed+=1
                    state.pending=None
                    state.last=None
                    since=t
                    if k==4:third=t
                    after=io.pulse('r2',.07)+.396
                else:
                    cmd=camera(1,dx*1.10,dy if abs(dy)>5 else 0)
                    if cmd:after=io.pulse(*cmd)+.188
                continue
            continue
        if prev_score==6 and not slow:
            single=True
            state.ids=(2,)
            state.confirmed=4
        if prev_score!=6 and fourth and t-fourth>.75 and m and len(m[2])==2 and 39<dist(*m[2])<51 and max(v for u,v in m[2])>18 and not slow:
            fourth=None
            state.pending=None
            single=False
            state.ids=(3,2)
            state.confirmed=3
            before=[]
        if not single and not fourth and not third and state.last is None and m and len(m[2])==3 and t-start>.62 and all(39<dist(a,b)<82 for i,a in enumerate(m[2]) for b in m[2][:i]) and max(v for u,v in m[2])>18 and min(u for u,v in m[2])<-17:
            state.ids=(4,3,2)
            state.confirmed=2
            state.offset=(0,2.)
            state.radius=38.
        if not single and not fourth and ((state.ids[0]==1 and state.pending and t-state.pending>.48) or state.ids[0]==4):
            if m and m[0] and (len(m[2])>=2 or slow):
                x,y,pts=m
                u,v=min(pts)
                if slow and u>-30:
                    probe=rim(f)
                    if probe and probe[0]==x:u,v=min(probe[2])
                if u<(-28 if slow else -16) and 31<hypot(u,v-1)<45 and v<(23 if slow else 33):
                    dx,dy=x+u-640,y+v-360
                    if slow:dy+=1.3
                    if hypot(dx,dy)<9.5:
                        io.mark('tredje',f)
                        io.log('ringtryk',4,dx,dy)
                        state.ids=(3,2)
                        state.confirmed=3
                        state.pending=None
                        state.last=None
                        third=t
                        tries+=1
                        after=io.pulse('r2',.07)+.34
                        continue
                    cmd=camera(1,dx,dy if abs(dy)>6 else 0)
                    if cmd:after=io.pulse(*cmd)+.171
                    continue
            if slow:continue
        if not single and (len(state.ids)<=2 or (state.last is None and t-start>.34 and m and 205<m[1]<471)):
            edge=m if m and len(m[2])<=2 and (not slow or len(m[2])==2) else rim(f)
            if edge and (len(edge[2])<3 or not m or third):
                ex,ey,pp=edge
                pair=[(u,v) for u,v in pp if v>5]
                if not fourth and state.last is None and len(pp)==2 and 39<dist(*pp)<51 and max(v for u,v in pp)>19:
                    state.ids=(3,2)
                    state.radius=38.
                    state.offset=(0,2.)
                    state.confirmed=3
                if len(state.ids)==2 and state.pending is None and pair and not fourth and not slow:
                    if len(pp)!=2 or not 38<dist(*pp)<53:continue
                    a=np.arctan2(sum(u for u,v in pp),sum(v for u,v in pp))
                    if abs(a)>.98:continue
                    before.append((t,a))
                    before=[pt for pt in before if t-pt[0]<.16]
                    if t-before[0][0]<.062:continue
                    speed=(a-before[0][1])/(t-before[0][0])
                    _,speed=state_fit(before,15.58,.05) or (a,speed)
                    z=frem(a,speed,.176,15.58,.05)[0]-.628
                    dx,dy=ex+38*np.sin(z)-640,ey+38*np.cos(z)-360
                    if hypot(dx,dy)<9.6:
                        io.mark('fjerde',f)
                        io.log('ringtryk',3,dx,dy)
                        state.pending=fourth=t
                        tries+=1
                        after=io.pulse('r2',.07)+.26
                    elif hypot(ex-671,ey-339)>7:
                        cmd=camera(1,ex-671,ey-339)
                        if cmd:after=io.pulse(*cmd)+.173
                    continue
                if len(state.ids)==2 and state.pending is None and pair and not fourth:
                    from .rotation import evolve
                    a,w=evolve(state.angle,state.omega,state.ids, (t-state.last)*state.speed) if state.last else (0.,0.)
                    left=(38*np.sin(-.628-a),2+38*np.cos(-.628-a))
                    u,v=min(pair,key=lambda q:dist(q,left))
                    if dist((u,v),left)<25:
                        spot=(ex+u,ey+v)
                        dx,dy=spot[0]-640,spot[1]-360
                        if hypot(dx,dy)<8.6:
                            if t-press_at<1.23:continue
                            press_at=t
                            io.mark('fire',f)
                            io.log('ringtryk',3,dx,dy)
                            state.pending=t
                            fourth=t
                            tries+=1
                            after=io.pulse('r2',.07)+.25
                            continue
                        cmd=camera(1,dx*1.04,dy*.97)
                        if cmd:after=io.pulse(*cmd)+.17
                        continue
                if (state.pending or not m) and len(pair)==1 and (not state.pending or t-state.pending>.4):
                    m=ex,ey,pair
        if fourth and slow and t-fourth>.38:
            rr=rim(f)
            if rr:
                x,y,pp=rr
                cand=[(u,v) for u,v in pp if v>=4 and u>2]
                if cand and t-finalfire>.69:
                    u,v=max(cand)
                    dx=x+u-642
                    dy=y+v-359
                    io.log('sidst',dx,dy,rr)
                    if hypot(dx,dy)<=6.9:
                        if t-press_at<1.23:continue
                        press_at=t
                        io.mark('sidstering',f)
                        io.log('ringtryk2',dx,dy)
                        finalfire=t
                        after=io.pulse('r2',.072)+.25
                    else:
                        cmd=camera(1,dx*.98,dy*.96)
                        if cmd:after=io.pulse(*cmd)+.175
                    continue
        if m and len(m[2])==1 and (single or (state.last is None and not third and t-start>.44) or (len(state.ids)<=2 and state.pending and t-state.pending>.36)):
            x,y,pts=m
            u,v=pts[0]
            if 32<hypot(u,v)<43 and v>8:
                recent.append((t,np.arctan2(u,v)))
                recent=[row for row in recent if t-row[0]<.268]
                if len(recent)>=2 and t-recent[0][0]>.046 and t-finalfire>.51:
                    single=True
                    omega=(recent[-1][1]-recent[0][1])/(t-recent[0][0])
                    a=recent[-1][1]
                    rate=.16 if slow else 1.
                    if not slow:
                        a,omega=state_fit(recent,19.26,.05) or (a,omega)
                    def predict(delay):
                        z=delay*rate
                        th=frem(a,omega/rate,z,19.26,.05)[0]
                        return x+38*np.sin(th)-640,y+38*np.cos(th)-360
                    dx,dy=predict(.182)
                    io.log('pendul',round(a,4),round(omega,4),round(dx,2),round(dy,2))
                    if hypot(dx,dy)<9.6:
                        if slow and t-press_at<1.23:continue
                        press_at=t
                        io.mark('sidstering',f)
                        io.log('ringtryk2',dx,dy)
                        finalfire=t
                        after=io.pulse('r2',.068)+.215
                    elif hypot(dx,dy)>10:
                        dx,dy=predict(.51) if slow else (x-640,y-323)
                        cmd=camera(1,dx*.92,dy*.78) if hypot(dx,dy)>6.5 else None
                        if cmd:after=io.pulse(*cmd)+.177
                continue
        if single or third or fourth:continue
        if prev_score==3 and state.last is None and m and len(m[2])==4 and not slow and t-start>.47:
            if all(y>-27 for x,y in m[2]):
                state.ids=(1,4,3,2)
                state.radius=38.
                state.offset=(0,1.8)
        spot=state.see(m,t,count)
        io.log('ring',power,m,state.ids,state.angle,state.omega,spot)
        if not spot:continue
        expected=m[0]
        dx,dy=state.delta(spot,.205)
        if hypot(dx,dy)<=9.2:
            if not slow:
                if state.ids[0]==0 and prev_score<=2:continue
                if not power or power<48:
                    if state.ids[0]==0:raise Lost('Focus er ikke fuld')
                    state.pending=t
                    tries+=1
                    after=io.pulse('r2',.074)+.16
                    continue
                switch(io)
                slow=t
                state.speed=.16
                after=io.now()+.17
                continue
            if state.pending or tries>=9:continue
            if t-slow>.9 and power==100:break
            state.pending=io.now()
            tries+=1
            io.mark('cirkel',f)
            io.log('ringtryk',state.ids[0],dx,dy)
            after=io.pulse('r2',.076)+.14
        elif not slow:
            cmd=camera(1,dx*.95,dy*.754)
            if cmd:after=io.pulse(*cmd)+.188
        else:
            dx,dy=state.delta(spot,.56)
            mag=hypot(dx,1.81*dy)
            if mag<4:continue
            cmd=camera(1,dx*1.17,dy*1.05)
            if cmd:after=io.pulse(*cmd)+.195
    io.mark('ringstop',f)
    raise Lost('Hjul kræver billedkontrol')
