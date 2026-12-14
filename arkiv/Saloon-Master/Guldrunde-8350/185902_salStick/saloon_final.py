"""PS5 Story Mode, Saloon Master at Rodgers Ranch. Use booth 4."""
from functools import lru_cache
import sys

import cv2 as cv

from frames import capture as grab, ms, viewer
from hunting_sticks import Controller, guard, wait as sleep
from saloon_hud import result_pause
import saloon_board as sb
import saloon_master as sa


def read_board(c, f):
    a = c.read(f)
    if a[2] is not None and a[0] is not None and (a[1] or a[3] >= 0 or a[4] >= 0):
        return a


def newrun(c, p):
    first = grab(p)
    sleep(.18)
    selected = grab(p)
    if first.key == selected.key:
        raise ValueError('No fresh frame')
    c.s.require_retry(selected)
    c.pics['before'] = selected
    p.tap('cross', .084)
    sleep(3)
    c.started = True
    for _ in range(125):
        guard()
        frame = grab(p)
        points, _, clock, _, _ = c.read(frame)
        if points == 0 and clock == 60000 and c.s.hud(frame):
            c.pics['start'] = frame
            c.start = ms()
            p.press('l2')
            sleep(.65)
            return
        sleep(.05)
    raise ValueError('Saloon Master clock not found')


def active(c, f):
    if c.s.hud(f):return True
    score,mult,t,num,pen=c.read(f)
    return t is not None and score is not None and 0<=t<=60000 and (num>=0 or pen>=0 or mult)

def finish(c,p):
    if getattr(c,'stale',False):return
    sleep(.34)
    f=grab(p)
    c.pics['end']=f
    for i in range(110):
        guard()
        if c.s.end_screen(f):
            if not c.s.bottom(f):p.tap('up',.08);sleep(.61);f=grab(p)
            if c.s.end_screen(f):
                c.pics['final']=f
                p.tap('options',.085);sleep(.976);f=grab(p)
                c.pics['resultPause']=f
                print('result pause',result_pause(f),flush=True);return
        elif active(c, f):
            score,_,t,*_=c.read(f)
            if t and t>2250 and (score or 0)<sa.GOLD:
                p.tap('options',.08);sleep(.957);f=grab(p)
                c.pics['pause']=f;print('pause',c.s.paused(f),flush=True);return
        elif c.s.paused(f) or result_pause(f):break
        sleep(.232);f=grab(p)
    c.pics['check']=f


# Clock windows for the 60-second Master round. X/Y coordinates on the archived board.
R,L,B=sa.RIGHT,sa.LEFT,sa.REF
CARDS={
 1:(644,521,60,53,34,2,[(B,22,681,521),(R,10,495,395)]),
 2:(860,499,60,52,0,1,[(B,22,860,499),(R,10,656,369)]),
 3:(582,501,60,49,-13,1,[(B,30,599,502),(B,38,575,505)]),
 4:(828,501,59,46,0,1,[(R,32,628,383)]),
 5:(676,522,56,41,33,1,[(B,70,718,523),(R,61,561,397)]),
 6:(974,523,55,40,-32,1,[(B,78,978,525),(R,61,792,396)]),
 7:(913,503,54,38,0,2,[(B,78,913,503),(R,66,703,375)]),
 8:(981,492,53,32,0,2,[(R,80,765,366),(B,91,981,497)]),
 9:(839,503,48,29,0,2,[(B,126,839,503),(R,123,638,372)]),
 10:(707,508,45,24,0,2,[(B,134,707,508),(R,123,509,375)]),
 11:(780,346,45,20,0,2,[(B,142,780,346)]),
 12:(548,504,44,21,0,1,[(B,142,548,504)]),
 13:(593,504,43,20,-16,1,[(B,150,593,504)]),
 14:(429,483,40,18,0,2,[(L,154,703,350)]),
 15:(345,515,39,16,0,1,[(L,164,619,383)]),
 16:(482,532,38,13,22,0,[(L,170,756,397)]),
 17:(542,503,34,11,0,1,[(L,183,816,374)]),
 18:(683,536,30,7,0,2,[(B,214,683,536)]),
 19:(860,498,26,0,0,1,[(B,246,860,498),(R,231,656,372)]),
 20:(740,498,26,0,0,1,[(B,246,740,501),(R,236,538,376)]),
 21:(782,346,25,0,0,1,[(B,246,782,346)]),
 22:(891,337,25,0,-15,1,[(B,246,918,337),('185632_salStick',270,936,194)]),
 23:(715,348,24,0,0,2,[('185632_salStick',270,781,207),('185632_salStick',261,573,341)]),
 24:(607,341,23,0,0,2,[('185632_salStick',270,667,200)])
}
CLOSE={3:(32,644,334),4:(38,643,337),5:(84,643,362),6:(72,644,326),
       8:(93,634,365),9:(143,630,360),10:(148,637,337),11:(154,642,333),
       12:(183,643,333),14:(168,640,329),15:(166,677,322),16:(183,615,351),
       19:(225,645,355),20:(236,641,361),21:(244,636,358)}
ORDER=list(CARDS)
WIDE={1:(60,126),3:(47,40),5:(68,90),6:(55,72),13:(47,28),16:(64,52),22:(91,25)}

@lru_cache(maxsize=32)
def gallery(k):
    out=[]
    items=CARDS[k][6].copy()
    silver={4:(54,640,355),5:(86,636,361),8:(110,644,359),20:(236,644,365),19:(228,638,356)}
    if k in silver:items.append(('185445_salStick',*silver[k]))
    if k in CLOSE:items.append(('185230_salStick',*CLOSE[k]))
    for d,i,x,y in items:
        b=sa.photo(d,i)[y-16:y+30,x-17:x+18]
        out.append((cv.cvtColor(b,cv.COLOR_BGR2GRAY),sb.colors(b[2:-1,3:-3])))
    return out


def detect(f,pose,k):
    z,w,q=pose
    xc,yc,*_=CARDS[k]
    x,y=xc+z,yc+w
    a,b=WIDE.get(k,(0,0))
    if k==15:a,b=48,48
    left=max(221,x-45-a)
    right=min(1180,x+46+b)
    if right-left<36 or not 112<y<558:return
    g=f.gray[y-39:y+53,left:right]
    score,(u,v)=max(cv.minMaxLoc(cv.matchTemplate(g,tg,cv.TM_CCOEFF_NORMED))[1::2] for tg,tc in gallery(k))
    sx,sy=left+u+17,y+v-23
    if score<.739 and k not in (4,8,12,16,17,20):
        rg=sb.colors(f.bgr[y-34:y+49,left:right])
        sim,(u,v)=max(cv.minMaxLoc(cv.matchTemplate(rg,tc,cv.TM_CCOEFF_NORMED))[1::2] for tg,tc in gallery(k))
        if sim>.81 and score>.44:
            score=sim;sx,sy=left+u+14,y+v-20
    if abs(sy-y)>17:return
    if score>(.765 if k in (4,8,12,17,20) else .705):
        return k,sx,sy,round(score,3)


def play(c,p):
    prev=None
    lock=None
    done=set()
    count={}
    hint=None
    taps=0
    last=-1000
    start=ms()
    bad=n=0
    refreshed=False
    while ms()-start<73800:
        guard();f=grab(p)
        if prev is None or prev.key!=f.key:prev=f
        elif f.ready-prev.ready>400:
            c.stale=True;return
        info=read_board(c, f)
        if not info:
            if c.s.end_screen(f):return
            bad+=1
            if bad>=13:return
            sleep(.047);continue
        points,mult,t,bull,pen=info
        if t<550 or points>=sa.GOLD:return
        pose=sa.align(f.gray,hint)
        tag='h'+str(n);n+=1
        if not pose:
            c.pics['lost']=f;bad+=1
            if bad>=7:print('no board',t,flush=True);return
            sleep(.056);continue
        bad=0
        z,w,q=pose;hint=(z,w)
        if t==60000:
            c.pics[tag]=f
            c.events.append((tag,points,mult,t,bull,*pose,0,0,0,0,pen))
            if abs(z-31)>21 or abs(w+191)>13:
                sb.stick(p,z-31,w+191);hint=(31,-191)
            else:sleep(.055)
            continue
        if 0 < t < 60000:
            c.pics.setdefault('go', f)
        options=[]
        for k in ORDER:
            if k in done:continue
            _,_,hi,lo,*_=CARDS[k]
            if not lo*1000<t<=hi*1000:continue
            if k>=5 and 3 not in done and t>52400:continue
            if k in (5,6) and 7 in done or k in (10,12,13) and 14 in done:continue
            if k==17 and (12 in done and 16 not in done or t<19300):continue
            if k>=9 and 7 not in done and t>38700:continue
            if k>=14 and 10 not in done and t>31800:continue
            if k==17 and 12 not in done and t>22300:continue
            if k>=19 and 18 not in done and t>16100:continue
            if k in (12,13,16,17) and 18 in done:continue
            if k in (23,24) and 21 not in done and t>9200:continue
            opt=detect(f,pose,k)
            if opt:options.append(opt)
        choice=options[0] if options else (0,0,0,0)
        if lock:
            pk,rx,ry,at=lock
            if 0<=at-t<2460 and pk not in done:
                speed=CARDS[pk][4]
                alt=next((it for it in options if it[0]==pk),None)
                if alt:choice=alt
                elif at-t<(680 if speed else 1900):choice=pk,rx+z+round(speed*(at-t)/1000),ry+w,.62
                else:lock=None
            else:lock=None
        k,x,y,sim=choice
        c.events.append((tag,points,mult,t,bull,*pose,*choice,pen))
        if k or n%3==1:c.pics[tag]=f
        if not k:
            nxt=next((k for k in ORDER if k not in done and k>max(done,default=0) and CARDS[k][3]*1000<t<=(CARDS[k][2]+1)*1000),0)
            if 3 in done and 4 not in done and t>48700:nxt=4
            if 4 in done and 5 not in done and t>44000:nxt=5
            if 8 in done and 9 not in done:nxt=9
            if 11 in done and 12 not in done and 14 not in done and t>24900:nxt=12
            if 17 in done and 18 not in done and t>12000:nxt=18
            if 21 in done and 23 not in done and t<10400:nxt=23
            if not refreshed and taps>=15 and ((8 in done and t>35800) or (17 in done and t>14700) or taps>=31):
                c.pics['gap']=f;p.tap('square',.08);sleep(1.86);refreshed=True;continue
            if nxt:
                tx,ty=CARDS[nxt][:2]
                dx,dy=tx+z-640,ty+w-339
                if abs(dx)>39 or abs(dy)>41:
                    sb.stick(p,dx,dy);hint=(z-dx,w-dy);continue
            sleep(.071);continue
        if not lock or sim>.71:lock=k,x-z,y-w,t
        hits=count.get(k,0)
        if ms()-last<428:sleep(.031);continue
        speed,extras=CARDS[k][4:6]
        if k in (1,5) and x-z>748 or k==3 and x-z<550 or k==6 and x-z<934:
            speed=0
        if k in (3,15) or k==2 and t<55400 or k==5 and t<45500:extras=0
        if k==22 and x-z<895:speed=0
        if k in (1,5,6) and sim<.7 and hits and lock[3]-t>655:done.add(k);lock=None;continue
        bonus=hits<extras
        dx=x-640+round(speed*(.26 if k==5 else .182))
        dy=y-360+((33 if k in (1,5,6,16,18) else 25) if bonus else 0)
        if not bonus and k in (8,20):dy+=3
        if k==20:dx+=3
        if k==4 and not bonus:dx-=2;dy-=3
        if abs(dx)>(7 if bonus else 5) or abs(dy)>(8 if bonus else 5):
            if k>=3 and max(abs(dx),abs(dy))<=23:
                dx=round(.82*dx);dy=round(.89*dy)
            if speed:
                lead=dx+round(speed*.32)
                if abs(lead)>=4:dx=lead
            sb.stick(p,dx,dy);hint=(z-dx,w-dy);continue
        if ms()-f.received>138:continue
        p.tap('r2',.066);last=ms()-65;taps+=1
        sleep(.236)
        for jj in range(3):
            guard();after=grab(p);a=c.read(after)
            if a[0] is not None and a[0]!=points:break
            sleep(.067)
        b='pt'+str(taps);c.pics[b]=after
        c.events.append((b,*a[:4],k,a[4]))
        print(b,k,points,'=>',*a,flush=True)
        gain=(a[0] or 0)-points
        if gain<=0 or gain>=100*(mult or 1) or a[3]>bull>=0 or hits>=2 or k==20 and hits>=1:
            done.add(k);lock=None
        else:
            count[k]=hits+1
            lock=k,x-z,y-w,t
        if (a[0] or 0)>=sa.GOLD:
            p.release_all()
            for j in range(135):
                guard();a=grab(p)
                if c.s.end_screen(a):break
                sleep(.194)
            return


def run():
    guard()
    for folder, index, _, _ in sa.CAMS:
        sa.pattern(folder, index)
    for k in ORDER:
        guard()
        if not gallery(k):
            raise ValueError(f'Missing Saloon Master references for slot {k}')
    c = sa.Round()
    with viewer() as live:
        if live.playing():
            raise RuntimeError('busy')
        p = Controller(live, c)
        try:
            newrun(c, p)
            play(c, p)
        finally:
            p.release_all()
            try:
                if c.started and sys.exception() is None:
                    finish(c, p)
            finally:
                p.release_all()
                c.save()


if __name__ == '__main__' and sys.argv[1:] == ['retry']:
    run()
