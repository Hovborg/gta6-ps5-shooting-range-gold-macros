"""Fictional GTA VI Story Mode / Hunting Master. Only the verified challenge screen."""
from hunt_int import *
from market_advanced_score import _upper_right

BIG={4,10,14,16,20,32,33,34,40,44,49,57,59,60,70,73,96,97,102,111,112}
SMALL={2,6,9,12,13,15,18,21,29,31,35,38,45,51,53,61,62,72,75,76,88,90,94,101,110,113}
BEAR={3,7,24,36,52,54,55,77,78,83,84,103,104,105,106,127,128,129,130,131,132}
TINY={29,61,62,76,88,90,94,113}
@lru_cache(maxsize=1)
def fixed():
    src=art(pic('082644_huntMasterPlay/m4'))
    return [(src[t:b,l:r],l-137,t+23) for l,t,r,b in [(589,178,673,239),(683,154,773,223),(534,196,622,277)]]

def align(g):
    for ref,ox,oy in fixed():
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[48:405,80:1160],ref,cv.TM_CCOEFF_NORMED))
        z=x+80-ox
        w=y+48-oy
        if v>.892 and -380<z<436 and -152<w<152:return round(v,3),z,w
    return max(sunny_board(g))

def candidates(options,z,w):
    found=[]
    for value,x,y,j in sorted(options,reverse=True):
        if value<.805 or not 285<x-z<896 or not 267<y-w<445:continue
        kind='B' if j in BEAR else 'S' if j in SMALL else 'L' if j in BIG else 'R'
        if kind=='L' and y-w<350:continue
        if kind=='B' and y-w>365:continue
        if any(abs(x-u)<32 and abs(y-v)<38 for _,u,v,_,_ in found):continue
        found.append((value,x,y,kind,j))
    return found

def desired(item,extra):
    _,x,y,k,j=item
    if k=='B' and extra<2:return x,y-29
    if k=='S':
        return (x-15,y-8) if j in TINY else (x-20,y-9)
    if k=='L':return x-32,y-(4 if j==70 else 16)
    return x,y

def series(c,p,snap,seconds=75,win=10000):
    clock=BoardClock()
    start=ms()
    expired=0
    count=0
    n=0
    last_motion=0
    last_win=-1000
    last_shift=0
    credited=[]
    extra=0
    extra_pos=None
    last_choice=None
    strikes=0
    while ms()<start+seconds*1000:
        c.guard()
        f=capture(p)
        a=f.bgr
        h=read_hud(a)
        if not c.s.hud(f):return
        if h.score is None or h.time_ms is None:
            expired+=1
            if expired>7:return
            sleep(.046)
            continue
        expired=0
        try:
            if not clock.fresh(h.time_ms,f.received):
                sleep(.042)
                continue
        except FrozenBoard:
            c.frozen=True
            c.pics['stalled']=f
            p.release_all()
            return
        if not 460<h.time_ms<=60000:return
        if h.score>=win:
            sleep(h.time_ms/1000+.1)
            return
        q,z,w=align(f.gray)
        if q<.84:
            if count==0 or ms()-last_motion>1600:
                print('no arcade reference',q)
                return
            sleep(.066)
            continue
        icons=candidates(c.matcher(f.gray),z,w)
        t=h.time_ms
        tag='h'+str(n)
        n+=1
        num=_upper_right(a)
        if extra_pos and t<extra_pos[2]-3150:
            extra=0
            extra_pos=None
        def available(item):
            _,x,y,k,j=item
            for pos in credited[-5:]:
                v,u,key,at=pos
                if k==key and 0<=at-t<1050 and abs(x-z-v)<32 and abs(y-w-u)<28:return False
            return True
        def cost(item):
            value,x,y,k,j=item
            u,v=desired(item,extra)
            d=abs(u-640)+abs(v-360)
            if k=='B':d-=122
            if last_choice and k==last_choice[2] and abs(x-z-last_choice[0])<36 and abs(y-w-last_choice[1])<35 and last_choice[3]-t<1200:d-=165
            if extra_pos and k=='B' and abs(x-z-extra_pos[0])<28:d-=300
            return d-value*40
        options=sorted(filter(available,icons),key=cost)
        value,x,y,k,j=item=options[0] if options else (0.,0,0,'-',-1)
        c.events.append((tag,h.score,h.multiplier,t,q,z,w,value,x,y,j,k,num))
        if not options:
            if n%4==0:c.pics[tag]=f
            if ms()-last_motion>540 and ms()-last_win>645 and ms()-last_shift>1450 and (abs(z-186)>83 or abs(w-11)>50):
                last_shift=ms()
                shift(p,c,max(-290,min(290,z-186)),max(-75,min(75,w-11)))
                last_motion=ms()
            else:sleep(.046)
            continue
        c.pics[tag]=f
        u,v=desired(item,extra)
        dx=u-640
        dy=v-360
        last_choice=(x-z,y-w,k,t)
        tol=11 if k=='B' and extra<2 else 8 if k in ('B','L') else 7 if k=='R' else 5
        if abs(dx)>tol or abs(dy)>tol:
            zoom_tick(p,c,dx,dy)
            last_motion=ms()
            continue
        if num==0 or ms()-last_win<195 or ms()-f.received>152:
            sleep(.047)
            continue
        c.guard()
        p.tap('r2',.065)
        count+=1
        sleep(.282)
        after,r=snap('win'+str(count-1))
        if r.score is None or r.score<=h.score:
            sleep(.121)
            after,r=snap('delay'+str(count))
            if r.score is None:return
        if r.score<=h.score:
            credited.append((x-z,y-w,k,t))
            strikes+=1
            if strikes>=2:return
        else:
            strikes=0
            if k=='B' and 0<r.score-h.score<100*(h.multiplier or 1):
                extra+=1
                extra_pos=x-z,y-w,t
            else:
                credited.append((x-z,y-w,k,t))
                if k=='B':
                    extra=0
                    extra_pos=None
            last_choice=None
        last_win=ms()
