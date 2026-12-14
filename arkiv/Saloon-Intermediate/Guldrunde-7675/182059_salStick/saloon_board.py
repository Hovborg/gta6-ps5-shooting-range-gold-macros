"""Rodgers Ranch, Saloon Intermediate. Launch with Restart Challenge highlighted."""
from functools import lru_cache
import sys

import cv2 as cv
import numpy as np

from frames import BASE, capture as grab, ms, viewer
from hunting_sticks import Controller, guard, movement, wait as sleep
from saloon_play import intermission
from saloon_hud import panel
import saloon_intermediate as si


TRACE = '175538_salStick'
CARDS = (
    # phase, reference frame, UI centre, earliest and latest on the game clock
    (1,144,642,335,70,62), (2,6,789,335,67,55), (3,12,826,359,65,53),
    (4,41,923,335,60,46), (5,41,840,336,58,44), (6,54,584,335,55,42),
    (7,61,695,341,54,39), (8,91,731,335,49,31), (9,97,834,335,48,29),
    (10,97,985,347,47,27), (11,12,826,359,39,19), (12,144,641,335,38,18),
    (13,144,395,330,36,16), (14,308,300,314,30,9),
    (15,316,204,348,28,8), (16,324,355,337,27,7),
    (17,201,610,337,23,1), (18,61,695,341,22,1),
)
EXAMPLES = {5:(100,632,330),7:(128,622,335),9:(196,485,318),
            10:(196,633,330),13:(264,674,333),14:(308,542,315),18:(128,622,335)}
DAY = {9:(170,738,359), 13:(244,406,360),
       14:(304,641,338), 15:(316,548,370), 16:(324,700,356), 17:(336,537,335)}
PLACES = {k:(x,y) for k,i,x,y,early,late in CARDS}
EVE = {4:(88,613,334),5:(96,611,331),7:(152,637,359),18:(152,637,359)}
WINDOW = {7:(112,631,340),9:(173,738,359),18:(112,631,340),6:(100,637,332)}
NEAR = {4:(96,656,335),5:(96,575,335),9:(188,627,337),10:(194,640,352)}
NOON = {7:(113,638,333),9:(144,625,337),12:(224,457,336),13:(240,411,335),
        14:(327,636,332),15:(329,647,334),16:(327,695,351),17:(336,621,350),18:(113,638,333)}


@lru_cache(maxsize=24)
def noon(slot):
    i,x,y=NOON[slot]
    return cv.imread(str(BASE/'181134_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


@lru_cache(maxsize=24)
def near(slot):
    i,x,y=NEAR[slot]
    return cv.imread(str(BASE/'180941_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


@lru_cache(maxsize=24)
def window(slot):
    i,x,y=WINDOW[slot]
    return cv.imread(str(BASE/'180711_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


@lru_cache(maxsize=24)
def evening(slot):
    i,x,y=EVE[slot]
    return cv.imread(str(BASE/'180423_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


@lru_cache(maxsize=24)
def sunny(slot):
    i,x,y=DAY[slot]
    return cv.imread(str(BASE/'180156_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


@lru_cache(maxsize=24)
def additional(slot):
    i,x,y=EXAMPLES[slot]
    return cv.imread(str(BASE/'175926_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


@lru_cache(maxsize=42)
def source(i):
    p = BASE / TRACE / ('h%d.jpg' % i)
    if not p.exists():
        raise FileNotFoundError(p)
    return cv.imread(str(p), 0)


@lru_cache(maxsize=3)
def side(pos):
    p='181605_salStick/h194.jpg' if pos<0 else '181134_salStick/h327.jpg'
    return cv.imread(str(BASE/p),0)


def register(g,expected=None):
    if expected is not None and (expected < -245 or expected > 245):
        x0,y0=(-339,-23) if expected<0 else (343,15)
        r=side(x0)
        votes=[]
        for x,y in [(438,197),(408,121),(534,225),(592,190),(677,179),(735,229),(571,95),(879,243)]:
            roi=r[y:y+62,x:x+84]
            left=max(0,x+int(expected-x0)-116)
            q,(u,v)=cv.minMaxLoc(cv.matchTemplate(g[max(0,y-135):y+232,left:left+316],roi,cv.TM_CCOEFF_NORMED))[1::2]
            if q<.824:continue
            z,w=left+u-x+x0,max(0,y-135)+v-y+y0
            for a,b,q1 in votes:
                if abs(a-z)<11 and abs(b-w)<9:
                    return (round((a+z)/2),round((b+w)/2),round(max(q1,q),3))
            votes.append((z,w,q))
    ref = source(91)
    votes = []
    for x,y in [(566,267),(633,185),(719,247),(544,221),(773,211),
                (820,223),(632,260),(738,167),(450,239),(858,267),(913,222),(801,237)]:
        tpl = ref[y:y+52,x:x+66]
        left, top = max(x-466, 107), max(28, y-211)
        right=min(1222,x+535)
        if expected is not None:
            left=max(left,int(x+expected-78))
            right=min(right,int(x+expected+144))
            if right-left<66:continue
        area = g[top:y+266,left:right]
        q,(u,v) = cv.minMaxLoc(cv.matchTemplate(area,tpl,cv.TM_CCOEFF_NORMED))[1::2]
        if q < .78:
            continue
        z,w = left+u-x,top+v-y
        votes.append((z,w,q))
        group = [a for a in votes if abs(a[0]-z)<15 and abs(a[1]-w)<9]
        if (len(group)>=2 and min(a[2] for a in group)>(.85 if expected is not None else .882)) or len(group)>=3:
            return (int(np.median([a[0] for a in group])),
                    int(np.median([a[1] for a in group])),round(max(a[2] for a in group),3))


MID = {4:(106,609,340),5:(107,653,322),7:(144,630,343),8:(209,678,356),9:(218,632,333),
       10:(232,663,352),11:(295,829,359),12:(295,644,334),14:(353,640,360),18:(144,630,343)}


@lru_cache(maxsize=24)
def midday(slot):
    i,x,y=MID[slot]
    return cv.imread(str(BASE/'181355_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


def colors(a):
    return a[:,:,0].astype('float32')-a[:,:,2].astype('float32')


LATE = {11:(140,635,362),13:(167,649,363),15:(244,633,339),16:(252,645,363),17:(266,635,341)}


@lru_cache(maxsize=24)
def exact(k):
    i,x,y=LATE[k]
    return cv.imread(str(BASE/'181835_salStick'/f'h{i}.jpg'),0)[y-16:y+30,x-17:x+18].copy()


@lru_cache(maxsize=1)
def doorway():
    return cv.imread(str(BASE/'182025_salStick/h36.jpg'),0)[319:365,625:660].copy()


def refine(g,k,x,y):
    q,(u,v)=cv.minMaxLoc(cv.matchTemplate(g[y-35:y+49,x-42:x+43],exact(k),cv.TM_CCOEFF_NORMED))[1::2]
    if q>.74:return x+u-25,y+v-19
    return x,y


@lru_cache(maxsize=28)
def color_card(slot):
    k,i,x,y,_,_=CARDS[slot-1]
    d=TRACE
    if slot in (14,15,16):
        i,x,y=NOON[slot]
        d='181134_salStick'
    a=cv.imread(str(BASE/d/f'h{i}.jpg'))
    return colors(a[y-14:y+34,x-14:x+15])


def matches(g, reg, rem, credited,bgr=None):
    z,w,_ = reg
    last=max(credited,default=0)
    for slot,i,x,y,early,late in CARDS:
        if slot in credited or not late*1000 < rem <= early*1000:
            continue
        if slot<last:continue
        if slot in (12,13) and 11 not in credited and rem>29400:continue
        if slot>=13 and 12 not in credited and rem>28500:continue
        if slot>last+1 and slot in (5,10,16) and rem>{5:51400,10:37300,16:16100}[slot]:continue
        if slot>=14 and last<13 and rem>22500:continue
        if slot==16 and last<14:continue
        if slot>=17 and last<14 and rem>15200:continue
        x0,y0 = x+z,y+w
        if not (170<x0<1120 and 80<y0<550):
            continue
        bank = [source(i)[y-16:y+30,x-17:x+18]] if slot<14 or slot>16 else []
        if slot in EXAMPLES:bank.append(additional(slot))
        if slot in DAY:bank.append(sunny(slot))
        if slot in EVE:bank.append(evening(slot))
        if slot in WINDOW:bank.append(window(slot))
        if slot in NEAR:bank.append(near(slot))
        if slot in NOON:bank.append(noon(slot))
        if slot in MID:bank.append(midday(slot))
        if slot in LATE:bank.append(exact(slot))
        if slot in (1,12):bank.append(doorway())
        q,(u,v) = max(cv.minMaxLoc(cv.matchTemplate(g[y0-42:y0+56,x0-60:x0+61],
                                                 tpl,cv.TM_CCOEFF_NORMED))[1::2] for tpl in bank)
        valid=slot<4 or (abs(u-43)<=19 or abs(z)>=380) and abs(v-26)<=10
        if valid and q >= (.851 if slot in (1,2,12) else .71 if slot in (4,6,7,9,10,11,13,16,18) else .754):
            yield (slot,x0+u-43,y0+v-26,round(q,3))
        elif bgr is not None and slot in (1,2,3,4,6,8,9,10,11,12,13,14,15,16):
            cl=colors(bgr[y0-24:y0+44,x0-32:x0+33])
            sim,(px,py)=cv.minMaxLoc(cv.matchTemplate(cl,color_card(slot),cv.TM_CCOEFF_NORMED))[1::2]
            if sim>=(.758 if slot==9 else .808):
                yield (slot,x0+px-18,y0+py-10,round(sim,3))


def stick(p, dx, dy):
    if max(abs(dx),abs(dy))>74:
        dx*=.896
        dy*=.88
    x,y,dt = movement(dx,dy)
    if dt:
        try:
            p.stick('right',x,y)
            sleep(dt)
        finally:
            p.stick('right',0.,0.)
        sleep(.177)


def open_round(c, p):
    first = grab(p)
    c.pics['before'] = first
    sleep(.17)
    selected = grab(p)
    if first.key == selected.key:
        raise ValueError('No fresh frame')
    c.s.require_retry(selected)
    c.pics['selected'] = selected
    p.tap('cross', .083)
    c.started = True
    sleep(2.95)
    c.start = ms()
    for _ in range(120):
        guard()
        frame = grab(p)
        hud = panel(frame.bgr)
        if hud.score == 0 and hud.time_ms and 67000 < hud.time_ms <= 70000 and c.s.hud(frame):
            c.pics['start'] = frame
            p.press('l2')
            sleep(.546)
            return
        sleep(.047)
    raise ValueError('Saloon Intermediate clock not found')


def board(c,p):
    taken=set()
    extra={}
    n=0
    prev=None
    pressed=0
    wrong=0
    lost=0
    last_pan=0
    lock=None
    recent=0
    expected=None
    refreshed=False
    elapsed=ms()
    while ms()-elapsed<88000:
        guard()
        f=grab(p)
        if prev is None or prev.key!=f.key:
            prev=f
        elif f.ready-prev.ready>400:
            c.stale=True
            return
        h=panel(f.bgr)
        if not c.s.hud(f):
            if c.s.end_screen(f):
                return
            lost+=1
            if lost>6:return
            sleep(.049)
            continue
        if h.time_ms is None or h.score is None:
            sleep(.042)
            continue
        if h.score>=si.GOLD:
            p.release_all()
            print('gold',h,flush=True)
            return
        t=h.time_ms
        if t<700:return
        if t<70000:
            c.pics.setdefault('go', f)
        reg=register(f.gray,expected if t<58000 else None)
        if reg is None and (expected is None or t>=58000):
            reg=register(f.gray,-339) or register(f.gray,343)
        if reg is None and expected is not None and t<58000:
            reg=register(f.gray)
            if reg and abs(reg[0]-expected)>140:reg=None
        tag='h'+str(n)
        n+=1
        if not reg:
            c.pics['lost']=f
            lost+=1
            if lost>7:
                print('no board',t,flush=True)
                return
            sleep(.059)
            continue
        lost=0
        z,w,q=reg
        expected=z
        if not refreshed and pressed>=16 and 37000<t<53000 and not lock and (7 in taken or t<44800):
            c.pics['gap']=f
            p.tap('square',.083)
            refreshed=True
            sleep(1.81)
            continue
        opts=list(matches(f.gray,reg,t,taken,f.bgr))
        opt=opts[0] if opts else (0,0,0,0)
        if lock:
            prev_k,rx,ry,at=lock
            if prev_k not in taken and 0<=at-t<2860:
                opt=next((it for it in opts if it[0]==prev_k), (prev_k,rx+z,ry+w,.71))
                if prev_k>=4:
                    cx,cy=rx+z,ry+w
                    if 123<cx<1157 and 105<cy<615:
                        sim,(fx,fy)=cv.minMaxLoc(cv.matchTemplate(f.gray[cy-86:cy+91,cx-110:cx+111],tile,cv.TM_CCOEFF_NORMED))[1::2]
                        if sim>.68:
                            opt=prev_k,cx+fx-75,cy+fy-56,round(sim,3)
            else:
                lock=None
        k,x,y,score=opt
        if k in LATE and 200<x<1080:
            x,y=refine(f.gray,k,x,y)
            opt=k,x,y,score
        c.events.append((tag,h.score,h.multiplier,t,c.s.number(f),z,w,q,*opt))
        if n%4==1 or k:c.pics[tag]=f
        if t==70000:
            if ms()-last_pan>610 and (abs(z)>24 or abs(w)>19):
                stick(p,z,w)
                last_pan=ms()
            else:sleep(.05)
            continue
        if not k:
            if t>62000 and h.score==0 and t<65300:
                print('opening',reg,flush=True)
                return
            last=max(taken,default=0)
            nxt=next((k for k,i,x,y,hi,lo in CARDS if k not in taken and k>last and lo*1000<t<=(hi+2)*1000),0)
            if 10 in taken and 11 not in taken or 9 in taken and t<32200:nxt=11 if 11 not in taken and t>27000 else nxt
            if 11 in taken and 12 not in taken and t>28000:nxt=12
            if 11 in taken and 13 not in taken and t<=28000:nxt=13
            if 13 in taken and 14 not in taken:nxt=14
            if 7 in taken and 8 not in taken and t>43100:nxt=8
            home=640-PLACES[nxt][0] if nxt else 0
            if ms()-last_pan>540 and (abs(z-home)>49 or abs(w)>90):
                stick(p,z-home,w)
                expected=home
                last_pan=ms()
            else:sleep(.071)
            continue
        count=extra.get(k,0)
        if not lock:
            lock=k,x-z,y-w,t
            tile=f.gray[y-30:y+49,x-35:x+36].copy()
        if ms()-recent<421:
            sleep(.023)
            continue
        allowance=2 if h.multiplier!=5 else 1
        if k==11:allowance=2
        if k in (9,10,13,14,15,16,17,18):allowance=1
        if k in (13,14,16):allowance=0
        if k in (5,6,7) and t<=(56000-(k-5)*1900):allowance=1
        if k==5 and t<51900 or k==6 and t<48600 or k==7 and t<47600:allowance=0
        if k in (5,7,17,18) and h.multiplier==5:allowance=0
        bonus=count<allowance
        off= (36 if k in (3,10,11) else 26) if bonus else 0
        dx=x-640
        dy=y-360+off
        if k==2 and not bonus:dy+=2
        if k in (7,18) and not bonus:
            dx=z+52
            dy=w-23
        if abs(dx)>(7 if k<=3 or bonus else 5) or abs(dy)>(9 if bonus else 4 if k in (7,18) else 6):
            stick(p,dx,dy)
            expected=z-dx
            last_pan=ms()
            continue
        if intermission(f.bgr) or ms()-f.received>138:
            sleep(.036)
            continue
        p.tap('r2',.066)
        recent=ms()-65
        pressed+=1
        sleep(.236)
        for i in range(3):
            guard()
            frame=grab(p)
            after=panel(frame.bgr)
            if after.score is not None and after.score>h.score:break
            sleep(.072)
        b='pt'+str(pressed)
        c.pics[b]=frame
        c.events.append((b,after.score,after.multiplier,after.time_ms,c.s.number(frame),k))
        print(b,k,h.score,'=>',after.score,after.multiplier,after.time_ms,c.s.number(frame),flush=True)
        gain=(after.score or 0)-h.score
        if gain<=0:
            wrong+=1
            taken.add(k)
            if wrong>=2 and h.score<1200:return
        elif count>=2 or gain>=100*(h.multiplier or 1) or c.s.number(frame)>max(0,c.s.number(f)):
            taken.add(k)
        else:
            extra[k]=count+1
        if k in taken:lock=None
        if after.score is not None and after.score>=si.GOLD:
            p.release_all()
            print('gold',after.score,flush=True)
            return


def run():
    guard()
    c = si.Round()
    with viewer() as live:
        if live.playing():
            raise RuntimeError('busy')
        p = Controller(live, c)
        try:
            open_round(c, p)
            board(c, p)
        finally:
            p.release_all()
            try:
                if c.started and sys.exception() is None:
                    si.finish(c, p)
            finally:
                p.release_all()
                c.save()


if __name__ == '__main__' and sys.argv[1:] == ['retry']:
    run()
