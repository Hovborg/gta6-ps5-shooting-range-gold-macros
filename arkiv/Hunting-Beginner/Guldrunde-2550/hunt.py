"""GTA VI Story Mode. Verify the Hunting game panel and the cartoon artwork."""
from session import *
from advanced import pic,art
from functools import lru_cache
sys.path.insert(0,str(ROOT/'work/arcade_score'))
from arcade_score import read_hud

pattern=[
    ('050148_huntPlay/after',657,345,32,60,0),
    ('050237_huntPlay/view',753,356,34,52,10),
    ('050328_huntPlay/b30',623,422,48,85,11),
    ('050328_huntPlay/b36',543,366,35,51,9),
    ('050328_huntPlay/b55',645,369,32,58,0),
    ('050328_huntPlay/b87',599,349,26,40,6),
    ('050511_huntPlay/s6',905,373,36,64,4),
    ('050633_huntPlay/h119',652,329,46,109,22),
    ('051251_huntPlay/h55',615,317,27,17,28)]

@lru_cache(maxsize=32)
def sprite(i):
    key,x,y,w,u,v=pattern[i]
    return art(pic(key))[y-u:y+v,x-w:x+w].copy()

def locate(g,i):
    m=sprite(i)
    _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[118:539,192:1110],m,cv.TM_CCOEFF_NORMED))
    return round(score,3),192+x+pattern[i][3],118+y+pattern[i][4]

def hunting(a):
    if not read_hud(a).time_ms:return False
    gray=art(a)
    ref=art(pic('050300_huntPlay/s5'))
    for l,t,r,b in [(475,234,520,280),(562,186,613,243),(518,259,582,313),(685,205,739,267)]:
        if normscore(gray[63:399,141:1068],ref[t:b,l:r])>.81:return True
    return False

def stand(g):
    results=[]
    ref=art(pic('050300_huntPlay/s5'))
    for l,t,r,b in [(475,234,520,280),(562,186,613,243),(518,259,582,313),(685,205,739,267)]:
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[55:455,62:1155],ref[t:b,l:r],cv.TM_CCOEFF_NORMED))
        results.append((round(v,3),x+62-l,y+55-t))
    return results

def shift(p,c,dx,dy):
    c.guard()
    ax=abs(dx)
    if ax>=65:
        vx=np.sign(dx)*.965
        vy=np.clip(dy*1.52/ax,-.58,.58) if abs(dy)>=5 else 0
        dur=.129+.0011*ax if ax<150 else .174+.00083*ax
    elif ax>24 and abs(dy)<=1.05*ax:
        vx=np.sign(dx)*.91
        vy=np.clip(.022*dy,-.57,.57) if abs(dy)>4 else 0
        dur=.119+.00133*ax
    else:
        if ax<=3:dx=0
        if abs(dy)<3:dy=0
        step=max(abs(dx),abs(dy))
        mag=(.69 if ax>abs(dy) else .756) if step<14 else .89
        vx,vy=np.array([dx,dy*1.57])*mag/max(1,np.hypot(dx,dy*1.57))
        dur=.128+.00232*step if abs(dy)>=ax else .105+.00203*step
    try:
        p.stick('right',float(vx),float(vy))
        sleep(dur)
    finally:p.stick('right',0,0)
    sleep(.17 if ax<90 else .218)

def play(c,p,snap,route):
    for n,(indices,delay) in enumerate(route):
        earliest=ms()+delay
        timeout=earliest+3400
        count=0
        while ms()<=timeout:
            c.guard()
            if ms()<earliest:
                sleep(min((earliest-ms())/1000,.22))
                continue
            f,h=snap('a%d_%d'%(n,count))
            count+=1
            if h.time_ms is None or h.score is None or not hunting(f.bgr):return
            v,x,y,idx=max((*locate(f.gray,i),i) for i in indices)
            print('match',idx,v,x,y)
            if v<.799 or abs(x-640)>380 or abs(y-360)>156:
                sleep(.183)
                continue
            dx,dy=x-640,y-360
            if abs(dx)>5 or abs(dy)>4:
                shift(p,c,dx,dy)
                continue
            if ms()-f.received>110:continue
            c.guard()
            p.tap('r2',.074)
            sleep(.467)
            after,hh=snap('win'+str(n))
            if hh.score is None or hh.score<=h.score:return
            break
        else:return
    return True

def chase(c,p,snap,seconds=60,win=2500):
    start=ms()
    seen=0
    bonus=0
    last_win=start-600
    last_home=0
    count=0
    pending=0
    while ms()<start+seconds*1000:
        c.guard()
        f=capture(p)
        a=f.bgr
        h=read_hud(a)
        g=f.gray
        if (h.score is None or h.time_ms is None or h.time_ms<410 or not c.s.hud(f)):
            if not c.s.hud(f) or pending>=4 or (h.time_ms is not None and h.time_ms<410):return
            sleep(.096)
            pending+=1
            continue
        pending=0
        if h.score>=win:return True
        q,z,w=max(stand(g))
        if q<.787 and count==0:
            print('Different start angle',q,z,w)
            return
        options=[(*locate(g,i),i) for i in range(len(pattern))]
        candidates=[m for m in options if m[0]>=.805]
        value,x,y,idx=min(candidates,key=lambda m:abs(m[1]-640)+abs(m[2]-360)-50*m[0]) if candidates else max(options)
        tag='h'+str(count)
        c.events.append((tag,h.score,h.multiplier,h.time_ms,q,z,w,value,x,y,idx))
        count+=1
        if value<.805 or abs(x-640)>399 or abs(y-360)>149 or q<.787:
            if count%4==0:c.pics[tag]=f
            if q>=.797 and ms()-last_home>1210 and ms()-last_win>600 and (abs(z-122)>67 or abs(w)>45):
                last_home=ms()
                c.pics[tag]=f
                print(tag,'home',z,w,q)
                shift(p,c,max(-300,min(300,z-122)),max(-80,min(80,w)))
            else:sleep(.139)
            continue
        c.pics[tag]=f
        ox,oy,tx,ty={
            0:(-3,-44,7,6),2:(-5,-59,9,8),4:(-3,-43,7,6),6:(-3,-46,7,6),
            7:(0,-41 if bonus<2 else 0,12,10),8:(0,0,6,6)
        }.get(idx,(0,1,3,3))
        dx,dy=x+ox-640,y+oy-360
        print(tag,idx,value,dx,dy,h.score,h.time_ms)
        if abs(dx)>tx or abs(dy)>ty:
            shift(p,c,dx,dy)
            continue
        if ms()-f.received>120 or not hunting(a):continue
        c.guard()
        p.tap('r2',.074)
        sleep(.378 if idx!=7 else .488)
        after,hh=snap('win'+str(seen))
        seen+=1
        if idx==7:bonus+=1
        if hh.score is None or hh.score<=h.score:return
        if hh.score>=win:return True
        last_win=ms()
