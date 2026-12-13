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
    left=art(pic('083430_huntMasterPlay/h35'))
    return [(left[142:218,795:888],440,149)]+[(src[t:b,l:r],l-137,t+23) for l,t,r,b in [(589,178,673,239),(683,154,773,223),(534,196,622,277)]]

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

@lru_cache(maxsize=1)
def additional_refs():
    def patch(day,num,x,y,sx,sy,b,j,rx,ry):
        g=art(pic(day+'_huntMasterPlay/h'+str(num)))
        return g[y-sy:y+b,x-sx:x+sx],sx,sy,j,rx,ry
    return [patch('083124',123,522,358,16,19,21,140,331,339),
            patch('083124',239,751,352,47,135,-30,141,583,332),
            patch('082959',203,725,361,47,135,-30,142,583,332),
            patch('083124',267,839,332,33,86,-6,143,652,312),
            patch('082959',227,730,336,33,86,-6,144,582,312),
            patch('083124',251,769,355,47,135,-30,145,583,332),
            patch('083430',175,791,329,32,86,-7,146,505,314),
            patch('083430',131,696,376,36,101,-28,147,649,323),
            patch('083124',199,636,364,36,101,-28,148,523,323),
            patch('082959',38,645,357,36,101,-28,149,483,323)]

def extra_icons(g,z,w):
    out=[]
    for ref,dx,dy,j,l,t in additional_refs():
        u=l+z
        v=t+w
        spread=127 if j in (143,144,146,147,148,149) else 55
        x1=max(377,u-spread-dx)
        y1=max(119,v-24-dy)
        x2=min(1040,u+spread+dx)
        y2=min(493,v+24+ref.shape[0]-dy)
        if x2-x1<ref.shape[1] or y2-y1<ref.shape[0]:continue
        region=g[y1:y2,x1:x2]
        _,value,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,ref,cv.TM_CCOEFF_NORMED))
        if value<(.856 if j==140 else .796):continue
        xx=x1+x+dx
        yy=y1+y+dy
        out.append((round(value,3),xx,yy,'R' if j==140 else 'B',j))
    return out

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
        icons=candidates(c.matcher(f.gray),z,w)+extra_icons(f.gray,z,w)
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
            if k=='B':d-=170
            if j in (141,142,145):d-=45
            if last_choice and k==last_choice[2] and abs(x-z-last_choice[0])<36 and abs(y-w-last_choice[1])<35 and last_choice[3]-t<1200:d-=165
            if extra_pos and k=='B' and abs(x-z-extra_pos[0])<28:d-=300
            return d-value*40
        options=sorted(filter(available,icons),key=cost)
        value,x,y,k,j=item=options[0] if options else (0.,0,0,'-',-1)
        c.events.append((tag,h.score,h.multiplier,t,q,z,w,value,x,y,j,k,num))
        if not options:
            if n%4==0:c.pics[tag]=f
            if count in (5,6) and 45700<t<53500:
                home_z,home_w=355,-24
            else:
                home_z,home_w=275,11
            if ms()-last_motion>370 and ms()-last_win>286 and ms()-last_shift>1230 and (abs(z-home_z)>56 or abs(w-home_w)>44):
                last_shift=ms()
                shift(p,c,max(-378,min(378,z-home_z)),max(-75,min(75,w-home_w)))
                last_motion=ms()
            else:sleep(.046)
            continue
        c.pics[tag]=f
        u,v=desired(item,extra)
        dx=u-640
        dy=v-360
        last_choice=(x-z,y-w,k,t)
        tol=11 if k=='B' and extra<2 else 8 if k in ('B','L') else 7 if k=='R' else 5
        if k=='B' and extra>=2:tol=11
        if k=='B' and extra and extra_pos and (abs(x-z-extra_pos[0])>50 or abs(y-w-extra_pos[1])>32):extra=0;extra_pos=None
        if k=='L' and y-w>385 and x-z<365:tol=10
        if abs(dx)>tol or abs(dy)>tol:
            zoom_tick(p,c,dx,dy)
            last_motion=ms()
            continue
        if num==0 or ms()-last_win<151 or ms()-f.received>152:
            sleep(.047)
            continue
        c.guard()
        p.tap('r2',.065)
        count+=1
        sleep(.242)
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
