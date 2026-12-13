"""GTA VI Story Mode. Cartoon groups on the Hunting Intermediate board."""
from hunt import *
from market_advanced_score import _upper_right

artwork=[
 ('h7',678,346,26,23,48,10),
 ('h39',757,319,21,19,32,8),
 ('h39',805,347,22,50,12,6),
 ('h71',639,365,45,103,23,13),
 ('h91',646,424,35,75,12,8),
 ('h91',808,374,30,23,45,10),
 ('h7',648,346,20,48,5,6),
 ('h75',746,349,45,103,23,13),
 ('052025_huntIntPlay/h21',626,329,25,22,32,8),
 ('052025_huntIntPlay/h46',644,360,22,51,10,5),
 ('052025_huntIntPlay/h0',825,388,31,76,15,8),
 ('052025_huntIntPlay/h95',736,322,22,18,29,7),
 ('052025_huntIntPlay/h82',649,358,22,51,9,5),
 ('052155_huntIntPlay/h11',690,368,16,46,6,5),
 ('052155_huntIntPlay/h110',759,404,26,56,11,7),
 ('052155_huntIntPlay/h19',692,368,18,43,9,5),
 ('052155_huntIntPlay/h106',844,419,25,57,9,8),
 ('052415_huntIntPlay/h0',523,348,27,24,44,9),
 ('052510_huntIntPlay/h12',592,354,26,47,10,7),
 ('053000_huntIntPlay/focus',827,332,30,34,48,11),
 ('053000_huntIntPlay/focus',657,362,36,77,18,9),
 ('053000_huntIntPlay/focus',727,307,23,52,16,6),
 ('053000_huntIntPlay/f3',889,337,29,39,46,11),
 ('052926_huntIntPlay/focus2',641,350,28,34,41,11),
 ('053242_huntIntPlay/h31',834,363,44,114,20,13),
 ('053133_huntIntPlay/h67',823,315,26,25,48,11),
 ('053133_huntIntPlay/h71',552,339,26,25,45,11),
 ('053133_huntIntPlay/h110',652,363,27,19,43,11),
 ('054030_huntIntPlay/h243',781,320,19,17,28,8),
 ('054030_huntIntPlay/h243',686,348,16,42,7,6),
 ('054030_huntIntPlay/h167',609,360,27,25,48,11),
 ('054030_huntIntPlay/h167',687,366,24,52,12,7),
 ('054030_huntIntPlay/h167',799,413,31,72,17,10),
 ('054030_huntIntPlay/h94',853,394,26,70,14,9),
 ('054030_huntIntPlay/h208',886,396,28,70,14,9),
 ('054030_huntIntPlay/h105',674,371,17,47,5,6)]

def tinted(a):
    b,g,r=np.median(a[145:260:6,250:970:6],axis=(0,1))
    return b>g+9 and r>=g+3

def slow_game(p,c):
    c.guard()
    try:
        p.press('l3')
        p.tap('r3',.08)
    finally:p.release('l3')

def zoom_tick(p,c,dx,dy):
    a,b=abs(dx),abs(dy)
    if b<8:dy=0
    if a<8:dx=0
    sx=np.sign(dx)
    sy=np.sign(dy)
    if b>a*.93 and b>=9:
        mag=.934
        x=float(np.clip(dx*.81/b,-.76,.76))
        y=sy*mag
        dt=min(.338,.122+.00250*b+(abs(x)*.027))
    elif a>70:
        x=.971*sx
        y=float(np.clip(dy*1.78/a,-.79,.79))
        dt=.123+.00114*a if a<147 else .179+.000681*a
    elif a>=26:
        x=.91*sx
        y=float(np.clip(.038*dy,-.83,.83))
        dt=.11+.00138*a
    else:
        x=.75*sx if a>6 else .68*np.sign(dx or 0)
        y=.79*sy
        dt=.101+.0012*max(a,b)
        if a<8 and b<8:return shift(p,c,dx if a>4 else 0,dy if b>4 else 0)
    c.guard()
    try:
        p.stick('right',float(x),float(y))
        sleep(dt)
    finally:p.stick('right',0,0)
    sleep(.153 if a<90 else .17)

@lru_cache(maxsize=36)
def icon(i):
    key,x,y,w,u,v,r=artwork[i]
    return art(pic(('051759_huntIntPlay/' if '/' not in key else '')+key))[y-u:y+v,x-w:x+w].copy()

def icons_in(g,slow=False):
    region=g[144:507,260:1060]
    results=[]
    for i,(_,_,_,w,u,v,_) in enumerate(artwork):
        if not slow and (19<=i<=23 or 30<=i<=32):continue
        if slow and i<19 and i not in (1,2,3,7,9,16):continue
        heat=cv.matchTemplate(region,icon(i),cv.TM_CCOEFF_NORMED)
        _,score,_,(x,y)=cv.minMaxLoc(heat)
        results.append((round(score,3),260+x+w,144+y+u,i))
        if score>.80:
            for _ in range(2):
                heat[max(0,y-18):y+19,max(0,x-23):x+24]=0
                _,score,_,(x,y)=cv.minMaxLoc(heat)
                if score<.797:break
                results.append((round(score,3),260+x+w,144+y+u,i))
    return results

@lru_cache(maxsize=60)
def coarse(i):
    a=icon(i)
    return cv.resize(a[:a.shape[0]//2*2,:a.shape[1]//2*2],None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)

def quick(g,slow=False):
    region=g[144:508,260:1060]
    rough=cv.resize(region,None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)
    hits=[(0.,0,0,0)]
    for i,(_,_,_,w,u,v,_) in enumerate(artwork):
        if not slow and (19<=i<=23 or 30<=i<=32):continue
        if slow and i<19 and i not in (1,2,3,7,9,16):continue
        heat=cv.matchTemplate(rough,coarse(i),cv.TM_CCOEFF_NORMED)
        for _ in range(4):
            _,score,_,(x,y)=cv.minMaxLoc(heat)
            if score<.643:break
            heat[max(0,y-9):y+10,max(0,x-12):x+13]=0
            l=max(0,x*2-4)
            t=max(0,y*2-4)
            part=region[t:y*2+u+v+5,l:x*2+w*2+5]
            _,q,_,(dx,dy)=cv.minMaxLoc(cv.matchTemplate(part,icon(i),cv.TM_CCOEFF_NORMED))
            hits.append((round(q,3),260+l+dx+w,144+t+dy+u,i))
    return hits

def series(c,p,snap,seconds=60,win=5000):
    start=ms()
    count=0
    seen=0
    pending=0
    noscore=0
    in_group=0
    active_until=0
    reserve_checked=False
    previous=None
    last_win=start-600
    last_home=0
    for i in range(len(artwork)):icon(i)
    while ms()<start+seconds*1000:
        c.guard()
        f=capture(p)
        a=f.bgr
        h=read_hud(a)
        if h.score is None or h.time_ms is None or not c.s.hud(f):
            if not c.s.hud(f) or pending>=5:return
            sleep(.095)
            pending+=1
            continue
        if h.time_ms<470 or h.score>=win:return
        pending=0
        q,z,w=max(stand(f.gray))
        if q<.787 and count==0:
            print('Different start angle',q,z,w)
            return
        slow=tinted(a)
        if slow and 0<active_until<ms():
            active_until=0
            slow_game(p,c)
            sleep(.47)
            continue
        options=quick(f.gray,slow)
        def rank(t):
            v,x,y,j=t
            kind=1 if j in (0,1,5,8,11,17,19,22,23,25,26,27,28,30) else 2 if j in (3,7,24) else 3
            keep=.295 if kind==previous else 0
            if j in (0,5,17,19,22,23,25,26,27,30):keep+=.08
            return (v>=.81,v+keep-.0028*(abs(x-640)+abs(y-360)))
        options.sort(key=rank)
        value,x,y,idx=options[-1]
        tag='h'+str(count)
        c.events.append((tag,h.score,h.multiplier,h.time_ms,q,z,w,value,x,y,idx))
        count+=1
        if value<.81 or abs(x-640)>381 or abs(y-360)>139 or q<.787:
            if count%4==0:c.pics[tag]=f
            if slow and ms()+480<active_until:active_until=ms()+480
            if q>=.797 and ms()-last_home>2210 and ms()-last_win>1030 and (abs(z-153)>92 or abs(w)>50):
                last_home=ms()
                c.pics[tag]=f
                shift(p,c,max(-298,min(298,z-153)),max(-74,min(74,w)))
            else:sleep(.058)
            continue
        c.pics[tag]=f
        previous=1 if idx in (0,1,5,8,11,17,19,22,23,25,26,27,28,30) else 2 if idx in (3,7,24) else 3
        if 19000<h.time_ms<25000 and _upper_right(a) in (1,2,3,4,5) and not in_group and not slow and idx not in (3,7,24):
            in_group=1
            active_until=ms()+5400
            slow_game(p,c)
            sleep(.395)
            continue
        dx,dy=x-640,y-360
        tol=artwork[idx][-1]
        if idx in (2,6,9,12,13,15,18,21,29,31,35):
            dx-=18 if idx==29 else 21
            dy-=11
            tol=8 if idx!=29 else 6
        if idx in (4,10,14,16,20,32,33,34):
            dx-=32
            dy-=17
            tol=11
        print(tag,idx,value,dx,dy,h.score,h.time_ms)
        if max(abs(dx),abs(dy))>tol and not (abs(dx)<=tol+1 and abs(dy)<=tol+1 and idx in (0,1,3,5,7,8,11,17,24,25,26,27,28,30)):
            zoom_tick(p,c,int(dx*1.35) if slow else dx,int(dy*1.32) if slow else dy)
            continue
        if ms()-f.received>154 or not hunting(a):continue
        c.guard()
        p.tap('r2',.08)
        if slow:
            sleep(.115)
            slow_game(p,c)
            active_until=0
        sleep(.395)
        after,hh=snap('win'+str(seen))
        previous=None
        seen+=1
        if hh.score is None:
            sleep(.147)
            after,hh=snap("extra"+str(seen))
            if hh.score is None:return
        if hh.score<=h.score:
            if hh.multiplier and h.multiplier and hh.multiplier<h.multiplier:return
            sleep(.126)
            again,k=snap('delay'+str(seen))
            if k.score is None:return
            noscore=(noscore+1) if k.score<=h.score else 0
            if noscore>=2:return
        else:noscore=0
        last_win=ms()
        if idx in (3,7,24) and not reserve_checked and hh.score>h.score and h.time_ms>34000 and hh.time_ms and hunting(after.bgr) and _upper_right(after.bgr) in (1,2,3):
            c.guard()
            reserve_checked=True
            p.tap('square',.094)
            for tick in range(2):
                sleep(.326)
                probe,r=snap('interval'+str(tick))
                if r.time_ms is None and not c.s.hud(probe):return
