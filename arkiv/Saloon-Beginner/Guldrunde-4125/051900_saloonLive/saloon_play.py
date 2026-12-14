"""PS5 Story Mode, Saloon Beginner. Genbrug de gemte tider fra plads 4."""
from functools import lru_cache

from frames import BASE, capture, cv, ms, np, sleep, viewer
from session import Session
from ui import similar, contrast, normscore
from saloon_hud import panel, cycle_icons, intermission as original_intermission, result_pause
from hunt_int import zoom_tick


def intermission(bgr):
    if original_intermission(bgr):return True
    mask=cv.cvtColor(bgr[16:38,1219:1237],cv.COLOR_BGR2GRAY)>195
    zero,full=cycle_icons()
    errors=np.count_nonzero(mask^(zero>195))
    return bool(errors<=7 and errors+3<np.count_nonzero(mask^(full>195)))


@lru_cache(maxsize=60)
def source(key):
    a=cv.imread(str(BASE/(key+'.png')),0)
    if a is None:raise FileNotFoundError(key)
    return a


def saloon(g):
    for r,ox,oy in [('044032_saloonSet/moved',-6,9),('044015_saloonSet/moved',-53,-37),
                    ('043719_saloonLive/start72',-110,16),('043330_saloonLive/go',-51,20),('043111_saloonLive/go',-2,13),
                    ('042240_saloonLive/go',-121,18),('041928_saloonLive/go',-8,-19),
                    ('041628_saloonLive/go',70,1),('041321_saloonLive/go',8,15),
                    ('040348_saloonLive/go',-4,7),('040458_saloonLive/go',8,21),
                    ('033245_gold13/go_unknown',0,0),('033232_saloonSet/moved',0,0),
                    ('035323_saloonLive/go',2,-5),('035434_saloonLive/go',-86,41),
                    ('035938_saloonLive/end',3,-87),
                    ('034312_saloonLive/go',-52,31),('030545_gold13/go',0,0),('000905_round100/go',0,0)]:
        ref=source(r)
        votes=[]
        for l,t,w,h in [(410,192,103,84),(757,194,88,93),(602,467,114,64),(226,114,89,80)]:
            roi=g[t-65:t+h+65,l-155:l+w+155]
            q,(x,y)=cv.minMaxLoc(cv.matchTemplate(roi,ref[t:t+h,l:l+w],cv.TM_CCOEFF_NORMED))[1::2]
            if q>=.79:votes.append((x-155,y-65,q))
        for x,y,q in votes:
            group=[v for v in votes if abs(v[0]-x)<=15 and abs(v[1]-y)<=13]
            if len(group)>=2:return ox+round(np.median([v[0] for v in group])),oy+round(np.median([v[1] for v in group]))
    for key,dx,dy in [('044032_saloonSet/moved',-6,9),('043111_saloonLive/go',-2,13),('041928_saloonLive/go',-8,-19),
                      ('035323_saloonLive/go',2,-5),('000905_round100/go',0,0)]:
        movement=building_motion(g,source(key))
        if movement is not None:return movement[0]+dx,movement[1]+dy


def building_motion(g,ref):
    sift=cv.SIFT_create(nfeatures=1150,contrastThreshold=.033)
    band=np.zeros_like(g)
    band[115:471,173:1094]=255
    band[250:560,370:580]=0
    band[150:290,545:790]=0
    a,x=sift.detectAndCompute(ref,band)
    b,y=sift.detectAndCompute(g,band)
    if x is None or y is None or len(y)<2:return
    pts=[m for m,n in cv.BFMatcher().knnMatch(x,y,k=2) if m.distance<n.distance*.76]
    if len(pts)<15:return
    V=np.float32([a[m.queryIdx].pt for m in pts])
    U=np.float32([b[m.trainIdx].pt for m in pts])
    M,keep=cv.estimateAffinePartial2D(V,U,ransacReprojThreshold=5.0)
    if M is None or keep.sum()<14 or not .89<M[0,0]<1.11 or abs(M[1,0])>.09:return
    return tuple(map(int,np.rint(M@np.array([640,275,1])-[640,275])))


@lru_cache(maxsize=1)
def figures():
    result=[]
    for name,x,y,w,h,foot,kind in [
        ('033510_saloonLive/1a',640,325,24,24,36,1),
        ('035938_saloonLive/1a1',640,255,24,24,36,1),
        ('040024_saloonLive/1a1',641,295,24,24,36,1),
        ('040238_saloonLive/1a',640,322,24,24,36,1),
        ('040238_saloonLive/1a4',640,314,24,24,36,1),
        ('033619_saloonLive/2a2',640,335,16,16,25,2),
        ('040348_saloonLive/2a',640,334,16,16,25,2),
        ('040348_saloonLive/2d',640,334,16,16,25,2),
        ('040348_saloonLive/2v',640,359,16,16,25,2),
        ('040529_saloonLive/2a',640,335,16,16,25,2),
        ('040529_saloonLive/2v',640,360,16,16,25,2),
        ('040621_saloonLive/2a',640,335,16,16,25,2),
        ('040621_saloonLive/3fixed',618,313,17,17,24,3),
        ('040621_saloonLive/3v',627,357,17,17,24,3),
        ('040621_saloonLive/4a4',640,340,14,14,23,4),
        ('040714_saloonLive/5a',640,343,12,12,20,5),
        ('040714_saloonLive/6a4',640,341,13,14,22,6),
        ('040809_saloonLive/1a',644,305,24,24,36,1),
        ('040809_saloonLive/3fixed',618,313,17,17,24,3),
        ('040809_saloonLive/3v',630,360,17,17,24,3),
        ('040809_saloonLive/5a',640,343,12,12,20,5),
        ('040809_saloonLive/6a',640,341,13,14,22,6),
        ('040809_saloonLive/6v',640,359,13,14,22,6),
        ('040529_saloonLive/3a',605,313,17,17,24,3),
        ('040529_saloonLive/3a1',630,313,17,17,24,3),
        ('040529_saloonLive/3a2',655,313,17,17,24,3),
        ('033619_saloonLive/3a3',607,313,17,17,24,3),
        ('040310_saloonLive/3moving0',617,313,17,17,24,3),
        ('040310_saloonLive/3a1',642,313,17,17,24,3),
        ('040310_saloonLive/3v',619,358,17,17,24,3),
        ('034433_saloonLive/4a3',640,340,14,14,23,4),
        ('034536_saloonLive/4a3',640,317,14,14,23,4),
        ('034536_saloonLive/5a4',640,343,12,12,20,5),
        ('034536_saloonLive/5v',640,360,12,12,20,5),
        ('034536_saloonLive/6a2',640,342,13,14,22,6),
        ('034536_saloonLive/6v',640,365,13,14,22,6),
        ('035323_saloonLive/6a1',640,342,13,14,22,6),
        ('035323_saloonLive/6d',640,341,13,14,22,6),
        ('035323_saloonLive/6v',640,380,13,14,22,6),
        ('035743_saloonLive/6recheck',640,341,13,14,22,6),
        ('034841_saloonLive/7a2',628,323,15,16,24,7),
        ('034841_saloonLive/7a3',649,323,15,16,24,7),
        ('034841_saloonLive/7a4',657,323,15,16,24,7),
        ('035057_saloonLive/7moving2',628,323,15,16,24,7),
        ('035507_saloonLive/7v',643,352,15,16,24,7),
        ('040348_saloonLive/7a',595,321,15,16,24,7),
        ('040348_saloonLive/7a1',616,323,15,16,24,7),
        ('040348_saloonLive/7v',609,357,15,16,24,7),
        ('040944_saloonLive/7a',596,322,15,16,24,7),
        ('040944_saloonLive/7a1',627,324,15,16,24,7),
        ('040944_saloonLive/7v',629,357,15,16,24,7),
        ('035057_saloonLive/8a',638,326,15,16,25,8),
        ('035057_saloonLive/8a1',638,326,15,16,25,8),
        ('035609_saloonLive/8a',651,336,15,16,25,8),
        ('035609_saloonLive/8a1',655,325,15,16,25,8),
        ('040055_saloonLive/8a',637,336,15,16,25,8),
        ('041056_saloonLive/8a',650,328,15,16,25,8),
        ('041208_saloonLive/7fixed',628,323,15,16,24,7),
        ('041208_saloonLive/8a',638,326,15,16,25,8),
        ('041208_saloonLive/8v',638,358,15,16,25,8),
        ('041208_saloonLive/4a2',640,340,14,14,23,4),
        ('041321_saloonLive/8a',637,337,12,14,22,8),
        ('041321_saloonLive/8v',638,349,12,14,22,8),
        ('041321_saloonLive/9a3',639,341,13,14,22,9),
        ('041321_saloonLive/9a2',639,341,13,14,22,9),
        ('041321_saloonLive/9v',639,370,13,14,22,9),
        ('041321_saloonLive/10a',571,324,15,16,24,10),
        ('041321_saloonLive/9a2',577,326,15,16,24,10),
        ('041450_saloonLive/10a',640,342,15,16,24,10),
        ('041450_saloonLive/10v',640,361,15,16,24,10),
        ('041450_saloonLive/11a',640,342,15,16,24,10),
        ('041450_saloonLive/9a',640,340,13,14,22,9),
        ('041659_saloonLive/8v',638,352,13,14,22,8),
        ('041659_saloonLive/9a2',640,341,13,14,22,9),
        ('041659_saloonLive/11a3',640,343,12,14,22,5),
        ('041659_saloonLive/11v',640,359,12,14,22,5),
        ('042048_saloonLive/11a1',642,328,14,14,23,11),
        ('042048_saloonLive/11v',647,330,14,14,23,11),
        ('042048_saloonLive/12a',641,329,14,14,23,11),
        ('042048_saloonLive/12v',640,361,14,14,23,11),
        ('042324_saloonLive/11a1',651,317,14,14,23,11),
        ('042737_saloonLive/11a1',643,320,14,14,23,11),
        ('042737_saloonLive/11v2',640,359,14,14,23,11),
        ('042737_saloonLive/12a',621,331,14,14,23,12),
        ('042737_saloonLive/12shift',660,351,14,14,23,12),
        ('042926_saloonLive/12a',622,334,11,12,21,12),
        ('042926_saloonLive/12a1',646,350,11,12,21,12),
        ('043111_saloonLive/12a',621,333,12,14,23,12),
        ('043111_saloonLive/12shift0',644,349,12,14,23,12),
        ('043247_saloonLive/3fixed',618,313,17,17,24,3),
        ('043247_saloonLive/3v',634,359,17,17,24,3),
        ('043247_saloonLive/2a',640,335,16,16,25,2),
        ('043406_saloonLive/1a',644,308,24,24,36,1),
        ('043406_saloonLive/1v',640,354,24,24,36,1),
        ('043406_saloonLive/2v',640,359,16,16,25,2),
        ('043440_saloonLive/3a',605,313,17,17,24,3),
        ('043440_saloonLive/3fixed',617,313,17,17,24,3),
        ('043440_saloonLive/3v',632,360,17,17,24,3),
        ('043532_saloonLive/3v',634,355,17,17,24,3),
        ('043532_saloonLive/4a',640,340,14,14,23,4),
        ('043532_saloonLive/4a1',640,341,14,14,23,4),
        ('043625_saloonLive/2a',640,335,16,16,25,2),
        ('043625_saloonLive/2v',640,356,16,16,25,2),
        ('043625_saloonLive/4v',640,358,14,14,23,4),
        ('043625_saloonLive/5a',640,343,12,14,22,5),
        ('043625_saloonLive/5a2',640,343,12,14,22,5),
        ('044049_saloonLive/1a',640,325,24,24,36,1),
        ('044049_saloonLive/1v',640,355,24,24,36,1),
        ('044049_saloonLive/2a',640,335,16,16,25,2),
        ('044049_saloonLive/2v',640,356,16,16,25,2),
        ('044049_saloonLive/3a',605,313,17,17,24,3),
        ('044049_saloonLive/3fixed',617,313,17,17,24,3),
        ('044134_saloonLive/4a',640,340,14,14,23,4),
        ('044134_saloonLive/5a',640,343,12,14,22,5),
        ('044134_saloonLive/6a',640,341,13,14,22,6),
        ('044134_saloonLive/6a2',640,341,13,14,22,6),
        ('044235_saloonLive/1a1',640,259,24,24,36,1),
        ('044235_saloonLive/7fixed',628,323,15,16,24,7),
        ('044235_saloonLive/8a',638,326,15,16,25,8),
        ('044235_saloonLive/8a1',638,326,15,16,25,8),
        ('044350_saloonLive/4b',640,319,14,14,23,4),
        ('044632_salEnd/9a',640,341,13,14,22,9),
        ('044632_salEnd/10a1',640,340,13,14,22,9),
        ('044632_salEnd/9v',640,370,13,14,22,9),
        ('044632_salEnd/9a',571,323,15,16,24,10),
        ('044632_salEnd/9v',571,352,15,16,24,10),
        ('044700_salEnd/11a',646,327,14,14,23,11),
        ('044700_salEnd/11a1',641,328,14,14,23,11),
        ('044700_salEnd/11a4',640,328,14,14,23,11),
        ('044700_salEnd/11a1',618,331,11,12,21,12),
        ('044732_saloonLive/1d',640,324,24,24,36,1),
        ('044732_saloonLive/1v',640,355,24,24,36,1),
        ('044802_saloonLive/12a',622,330,11,12,21,12),
        ('044802_saloonLive/12shift0',644,353,11,12,21,12),
        ('044802_saloonLive/13a4',546,322,17,17,24,13),
        ('050408_saloonLive/13a1',560,336,16,16,23,13),
        ('050408_saloonLive/13a2',611,318,16,16,23,13),
        ('050900_saloonLive/13a',580,314,16,16,23,13),
        ('050900_saloonLive/13check0',618,326,16,16,23,13),
        ('050900_saloonLive/13check1',657,332,16,16,23,13),
        ('051245_saloonLive/13check0',640,335,16,16,23,13),
        ('051245_saloonLive/13check1',640,336,16,16,23,13),
        ('041659_saloonLive/12a',621,334,14,14,23,12),
        ('041659_saloonLive/12a1',621,334,14,14,23,12),
        ('041928_saloonLive/9a',640,340,13,14,22,9),
        ('041928_saloonLive/9v',640,358,13,14,22,9),
        ('041928_saloonLive/10a1',640,341,13,14,22,9),
        ('040055_saloonLive/9a3',637,329,15,16,25,9),
        ('040055_saloonLive/9d',640,330,15,16,25,9),
        ('040055_saloonLive/9v',640,361,15,16,25,9),
        ('040055_saloonLive/9a3',573,312,15,16,25,10),
        ('040055_saloonLive/9v',571,338,15,16,25,10),
        ('030545_gold13/0v6',640,354,24,24,36,1),
        ('000905_round100/0v6',640,354,24,24,36,1),
        ('030545_gold13/2v6',640,356,16,16,25,2),
        ('000905_round100/2v6',640,356,16,16,25,2),
        ('030545_gold13/4v3',636,353,17,17,24,3),
        ('000905_round100/4v3',629,357,16,17,24,3),
        ('030545_gold13/6v3',640,358,13,14,20,4),
        ('000905_round100/6v3',640,358,14,14,20,4),
        ('000905_round100/8v3',643,359,12,14,20,5),
        ('030545_gold13/10v3',640,367,13,14,20,6),
        ('000905_round100/10v3',641,357,15,14,22,6),
        ('000905_round100/12v3',644,325,15,14,24,7),
        ('000905_round100/16v3',640,358,17,17,26,9),
        ('000905_round100/18p',640,354,17,17,26,10)]:
        tpl=source(name)[y-h:y+foot,x-w:x+w]
        for scale in (1.,.945,1.055):
            patch=cv.resize(tpl,None,fx=scale,fy=scale,interpolation=cv.INTER_LINEAR)
            result.append((patch,round(w*scale),round(h*scale),kind))
    return result


def find(g,wide=62,slot=0):
    top=208 if slot==1 else 278
    area=g[top:409,640-wide:640+wide]
    best=(0.,0,0,0)
    allow={1:(1,),2:(2,),3:(2,3),4:(4,),5:(5,),6:(6,),7:(7,),
           8:(8,),9:(9,),10:(10,),11:(11,),12:(11,12),13:(13,)}.get(slot)
    for tpl,w,h,kind in figures():
        if allow is not None and kind not in allow:continue
        q,(x,y)=cv.minMaxLoc(cv.matchTemplate(area,tpl,cv.TM_CCOEFF_NORMED))[1::2]
        if q>best[0]:best=(round(q,3),x+w+640-wide,y+h+top,kind)
    if slot==2 and best[0]<.825:
        old=source('033619_saloonLive/2a')[288:386,603:677]
        if normscore(g[288:386,603:677],old)>.915:return (0.,0,0,0)
    return best


def finish(c,p):
    p.release_all()
    if getattr(c,'stale',False):return
    sleep(.36)
    f=capture(p)
    c.pics['end']=f
    c.guard()
    if c.s.hud(f):
        state=panel(f.bgr)
        if (state.score and state.score>=2900) or (state.time_ms and state.time_ms<4500):
            for i in range(178):
                c.guard()
                if not c.s.hud(f):break
                sleep(.183)
                f=capture(p)
    if c.s.hud(f) and not c.s.complete(f):
        p.tap('options',.085)
        sleep(.82)
        f=capture(p)
        if c.s.paused(f) and not c.s.paused_restart(f):
            c.guard()
            p.tap('right',.08)
            sleep(.41)
            f=capture(p)
        c.pics['pause']=f
        print('pause',c.s.paused_restart(f),flush=True)
        return
    for _ in range(25):
        c.guard()
        if (not c.s.restart(f) and not c.s.complete(f) and
            similar(f.gray,(556,72,723,100),c.s.r['restart_screen'])>.88 and
            similar(f.gray,(560,110,720,151),c.s.r['restart_screen'])>.84):
            p.tap('up',.061)
            sleep(.56)
            f=capture(p)
        if c.s.complete(f) or c.s.restart(f):
            c.pics['final']=f
            p.tap('options',.085)
            sleep(.88)
            f=capture(p)
            c.pics['resultPause']=f
            print('result pause',result_pause(f),flush=True)
            return
        if c.s.paused(f) or c.s.paused_restart(f) or result_pause(f):break
        sleep(.18)
        f=capture(p)
    c.pics['check']=f


def play(c,p,first_slot=1):
    last_frame=None
    def observe(tag,keep=True):
        nonlocal last_frame
        c.guard()
        f=capture(p)
        if last_frame is not None and f.key==last_frame.key and f.ready-last_frame.ready>334:
            sleep(.115)
            c.guard()
            f=capture(p)
            if f.key==last_frame.key:
                c.pics['stale']=f
                c.stale=True
                raise ValueError('unchanged picture')
        if last_frame is None or f.key!=last_frame.key:last_frame=f
        if keep:c.pics[tag]=f
        h=panel(f.bgr)
        good=c.s.hud(f)
        wide=32 if n in (4,5,6,9,10,11) else 62
        if n==13:wide=96 if tag=='13a' else 57
        q,x,y,k=find(f.gray,wide=wide,slot=n) if good and keep else (0.,0,0,0)
        row=(tag,h.score,h.multiplier,h.time_ms,c.s.number(f) if good else -1,q,x,y,k,round(ms()-c.start))
        if keep:c.events.append(row)
        if not good:raise ValueError('screen')
        return row
    def tap(n,a):
        c.guard()
        if intermission(c.pics[a[0]].bgr):
            for i in range(25):
                sleep(.079)
                c.guard()
                fresh=capture(p)
                if not c.s.hud(fresh):raise ValueError('end')
                if not intermission(fresh.bgr):
                    c.pics[n+'ready']=fresh
                    print(n,'ready',i+1,flush=True)
                    sleep(.459)
                    if n in ('4c','10c'):
                        now=capture(p)
                        c.pics[n+'verify']=now
                        q,x,y,_=find(now.gray,wide=30,slot=int(n[:-1]))
                        if q<.626 or abs(x-640)>12 or not 330<=y<=373:
                            p.release('l2')
                            return observe(n+'expired')
                    break
            else:raise ValueError('busy')
            c.guard()
        p.tap('r2',.081)
        sleep(.103)
        p.release('l2')
        sleep(.245)
        result=observe(n)
        if result[1] is None or result[1]==a[1]:
            sleep(.122)
            result=observe(n+'d')
        print(n,a[5:9],result[1:5],flush=True)
        return result
    def lock(tag):
        c.guard()
        p.press('l2')
        sleep(.526 if n<=3 else .435)
        return observe(tag)
    for n in range(first_slot,17):
        t=str(n)
        if n==13:
            a=lock('13a')
            for i in range(6):
                if not a[1] or a[1]>=4000 or not a[3] or a[3]<170:return
                if a[5]>.72 and 300<=a[7]<=368:
                    if 625<=a[6]<=644 and 310<=a[7]<=368:
                        if a[1]>=3875 or a[3]<1430 or intermission(c.pics[a[0]].bgr):
                            tap('13c',a)
                            return
                        c.guard()
                        p.tap('r2',.081)
                        sleep(.384)
                        h=observe('13b')
                        if not h[1] or h[1]<=a[1] or h[1]>=4000 or h[4]!=a[4]:return
                        if intermission(c.pics['13b'].bgr):return
                        c.guard()
                        try:
                            p.stick('right',.311,-.97)
                            sleep(.283)
                        finally:p.stick('right',0,0)
                        sleep(.183)
                        v=observe('13v')
                        if v[5]>.67 and 623<=v[6]<=654 and 343<=v[7]<=371:tap('13c',v)
                        return
                    if 563<=a[6]<=604 and 302<=a[7]<=328 and i<2:
                        c.guard()
                        try:
                            p.stick('right',-.78,-.97)
                            sleep(.266 if a[6]<590 else .222)
                        finally:p.stick('right',0,0)
                        sleep(.211)
                    elif 605<=a[6]<=624:sleep(.15)
                    elif 524<=a[6]<=737:
                        zoom_tick(p,c,a[6]-630,min(0,a[7]-333))
                        sleep(.121)
                else:sleep(.15)
                a=observe('13check'+str(i))
            return
        for i in range(5):
            a=lock(t+'a'+(str(i) if i else ''))
            if n==11 and (a[5]<.775 or a[6]<635 or a[6]>657):
                p.release('l2')
                sleep(.40)
                continue
            if n==9 and a[5]<.77:
                p.release('l2')
                sleep(.31)
                continue
            if n==10 and i==0 and a[5]<.65:
                side=find(c.pics['10a'].gray,wide=117,slot=10)
                if side[0]>.78 and 560<=side[1]<=601 and 300<=side[2]<=343:
                    c.guard()
                    try:
                        p.stick('right',-.903,-.639)
                        sleep(.238)
                    finally:p.stick('right',0,0)
                    sleep(.213)
                    a=observe('10side')
                    if a[5]>.70 and abs(a[6]-640)<8 and 350<=a[7]<=368:break
            if n==11 and a[5]>.78 and 635<=a[6]<=657 and 304<=a[7]<=331:
                c.guard()
                try:
                    p.stick('right',.334 if a[6]>=648 else 0,-.925)
                    sleep(.193 if a[7]<324 else .16)
                finally:p.stick('right',0,0)
                sleep(.233)
                a=observe('11align'+str(i))
                if a[5]>.71 and abs(a[6]-640)<8 and 331<=a[7]<=367:break
                p.release('l2')
                sleep(.275)
                continue
            if n==12 and a[8]==12 and a[5]>.79 and 610<=a[6]<=628 and 321<=a[7]<=345:
                ready=e[4]>b[4] and i==0
                c.guard()
                try:
                    p.stick('right',-.304,-.984)
                    sleep(.300)
                finally:p.stick('right',0,0)
                sleep(.219)
                a=observe('12shift'+str(i))
                if ready and a[1] and a[1]==e[1] and a[4]==e[4]:break
                if a[5]>.68 and abs(a[6]-640)<12 and 341<=a[7]<=368:break
                p.release('l2')
                sleep(.345)
                continue
            if n==12 and (a[5]<.77 or a[8]!=12):
                p.release('l2')
                sleep(.285)
                continue
            if n==7 and i==0 and a[1] and e[4]>b[4] and 3530<a[9]-e[9]<3940:
                # Samme sekvens fra sjette bullseye til den syvende figur foran hesten.
                sleep(max(.04,(5040-a[9]+e[9])/1000))
                v=observe('7fixed')
                if v[1]==e[1] and v[4]==e[4] and (v[5]>.64 or a[5]>.68 or e[1]==1350):
                    a=(*v[:5],v[5],627,323,7,v[9])
                    break
                a=v
            if n==8 and a[5]>.71 and 634<=a[6]<=667 and 316<=a[7]<=345:
                if 648<=a[6]:
                    p.release('l2')
                    sleep(.27)
                    continue
                if a[5]>.68 and abs(a[6]-640)<=7 and 313<=a[7]<=369:break
            if n==1 and a[5]>.68 and abs(a[6]-640)<8 and 235<=a[7]<306:
                c.guard()
                try:
                    p.stick('right',0,-.96)
                    sleep(min(.368,.146+.0035*(325-a[7])))
                finally:p.stick('right',0,0)
                sleep(.25)
                a=observe(t+'height'+str(i))
            if n==7 and a[5]>.685 and 590<=a[6]<=660 and 317<=a[7]<=332:
                for j in range(4):
                    if a[6]>=624:break
                    sleep(min(.52,(626-a[6])/23.))
                    a=observe(t+'moving'+str(j))
                if a[5]>.676 and 620<=a[6]<=644 and 317<=a[7]<=332:break
                p.release('l2')
                sleep(.365)
                continue
            if n==7:
                p.release('l2')
                sleep(.4)
                continue
            if n==3 and i==0 and a[1] is not None and a[3] and e[3] and 3690<=e[3]-a[3]<=4210 and e[4]==2:
                # Faste tider fra tredje figur på plads 4. Vent til cirka x=618.
                spawn=a
                sleep(max(.04,(4370-e[3]+a[3])/1000))
                moving=observe('3fixed')
                if moving[5]>.689 and 611<=moving[6]<=627 and 305<=moving[7]<=321:
                    a=moving
                    break
                if (spawn[5]>.714 and 596<=spawn[6]<=614 and 305<=spawn[7]<=318) or (
                        e[1]==250 and moving[1]==250 and 4220<=moving[9]-e[9]<=4530 and moving[4]==2):
                    a=(*moving[:5],spawn[5],618,313,3,moving[9])
                    break
                a=moving
            if n==3 and a[5]>.70 and 590<=a[6]<=652 and 305<=a[7]<=321:
                for j in range(4):
                    if a[6]>=616:break
                    sleep(min(.55,(618-a[6])/32.))
                    a=observe(t+'moving'+str(j))
                if a[5]>.69 and 611<=a[6]<=642 and 305<=a[7]<=321:break
                p.release('l2')
                sleep(.40)
                continue
            if n==3 and a[7]<324:
                p.release('l2')
                sleep(.40)
                continue
            if n==4 and not (abs(a[6]-640)<=5 and (335<=a[7]<=345 or (a[5]>.84 and 313<=a[7]<=320))):
                p.release('l2')
                sleep(.40)
                continue
            if a[5]>=.64 and abs(a[6]-640)<=10 and 306<=a[7]<=349 and a[1] is not None:
                if n==6 and a[7]<338:
                    sleep(.175)
                    a=observe('6rise')
                    if a[5]>.7 and abs(a[6]-640)<5:break
                else:break
            p.release('l2')
            sleep(.4)
        else:
            print('pose',a,flush=True)
            return
        if (n==3 and a[7]<=321) or (n==7 and a[7]<=332):
            c.guard()
            sleep(max(.128,.367-(a[6]-617)*.024) if n==3 else .128)
            p.tap('r2',.081)
            sleep(.281)
            b=observe(t+'b')
            print(t+'b',a[5:9],b[1:5],flush=True)
            if b[4]==a[4]+1:
                p.release('l2')
                if n==3 and b[1] and b[1]<475:return
                sleep(1.74 if n==3 else .55)
                continue
            c.guard()
            try:
                if n==3:
                    p.stick('right',min(.373,.267+.005*max(0,a[6]-626)),-.97)
                    sleep(.437)
                else:
                    p.stick('right',min(.4,.258+.008*(a[6]-625)),-.979)
                    sleep(.375)
            finally:p.stick('right',0,0)
            sleep(.143 if n==3 else .105)
            d=observe(t+'v')
            if d[1] is None:return
            if (d[5]>.60 and 624<=d[6]<=646 and abs(d[7]-360)<15) or (n in (3,7) and a[1] is not None and d[1]>a[1] and d[4]==a[4]):
                e=tap(t+'c',d)
                if e[1] is None or e[1]<=d[1]:return
                sleep((2.61 if e[4]>a[4] else 5.19) if n==3 else .38)
                continue
            print('moving offset',d,flush=True)
            return
        if n==12 and a[0].startswith('12shift'):
            c.guard()
            p.tap('r2',.081)
            sleep(.467)
            e=observe('12c')
            print('12c',a[5:9],e[1:5],flush=True)
            if e[1] is None or e[1]<=a[1] or e[1]>=4000:return
            if e[4]==a[4] and not intermission(c.pics['12c'].bgr):
                sleep(.183)
                v=observe('12follow')
                if v[1]==e[1] and v[4]==a[4]:
                    e=tap('12extra',v)
                    if not e[1] or e[1]>=4000:return
            p.release('l2')
            sleep(1.31)
            c.guard()
            try:
                p.stick('right',-.68,-.08)
                sleep(.183)
            finally:p.stick('right',0,0)
            sleep(.85)
            continue
        if n in (8,10,11) and a[7]>=349:
            e=tap(t+'c',a)
            if e[1] is None or e[1]<=a[1] or e[1]>=4000:return
            sleep(.4 if n==11 else 1.0)
            continue
        if n>=4:
            c.guard()
            p.tap('r2',.081)
            sleep(.397)
            b=observe(t+'b')
            if b[1] is None or b[1]==a[1]:
                sleep(.1)
                b=observe(t+'bd')
            print(t+'b',a[5:9],b[1:5],flush=True)
            if b[1] is None or b[1]<a[1]:return
            if b[4]==a[4]+1:
                p.release('l2')
                sleep({4:3.24,5:2.2,6:3.22,8:2.72,10:2.23}.get(n,.38))
                continue
            d=observe(t+'d')
            if n in (4,5,6,8,9,10,11,12) and a[5]>.64 and abs(a[6]-640)<6 and b[1]>a[1]:
                # The animation at this point has temporarily moved the entire picture.
                # Use the saved location before the first score, then verify the new view.
                d=(*d[:5],*a[5:9],d[9])
        else:
            b=tap(t+'b',a)
            if b[1] is None or b[1]<=a[1]:return
            if b[4]==a[4]+1:
                sleep(.32)
                continue
            sleep(.356)
            d=lock(t+'d')
        if n>=8 and b[1]==a[1] and b[2] and a[2] and b[2]<a[2]:return
        if d[5]<.625 or abs(d[6]-640)>19 or not 291<=d[7]<362 or d[1]!=b[1]:
            sleep(.185)
            d=observe(t+'recheck')
        if d[5]<.625 or abs(d[6]-640)>19 or not 291<=d[7]<362 or d[1]!=b[1]:
            print('repeat',d,flush=True)
            return
        aligned=d
        if d[7]<350:
            c.guard()
            duration={1:.267,2:.240,3:.240,4:.201,5:.201,6:.209,7:.239,8:.201,9:.226}.get(d[8],.219)
            if d[7]<317:duration=.341 if n==1 else .322
            elif n==1 and d[7]<323:duration=.286
            elif n==8:duration=.319 if a[7]<=337 else .262
            elif n==9:duration=.235 if a[7]>=336 else .298
            elif n==10:duration=.204 if a[7]>=336 else .283
            elif n in (11,12):duration=.212 if a[7]>=337 else .263
            elif d[7]<=331 and n>=7:duration=.298
            try:
                p.stick('right',0,-1)
                sleep(duration)
            finally:p.stick('right',0,0)
            sleep(.263)
            d=observe(t+'v')
        if n==1 and b[1]==25 and d[1]==25 and 307<=aligned[7]<=327 and abs(aligned[6]-640)<5:
            e=tap('1c',d)
            if e[1] is None or e[1]<=b[1]:return
            sleep(2.16)
            continue
        if n==2 and b[1]>a[1] and d[1]==b[1] and 332<=a[7]<=338 and abs(a[6]-640)<5:
            e=tap('2c',d)
            if e[1] is None or e[1]<=a[1]:return
            sleep(3.38)
            continue
        if n in (4,5,6,8,9,10,11,12) and abs(a[6]-640)<5 and b[1]>a[1] and d[1]==b[1] and d[4]==a[4]:
            e=tap(t+'c',d)
            if e[1] is None or e[1]<=a[1]:return
            if e[1]>=4000:return
            if n==11 and e[4]==a[4] and not intermission(c.pics[e[0]].bgr):
                sleep(.43)
                h=lock('11again')
                if h[5]>.78 and abs(h[6]-640)<5 and 339<=h[7]<=346 and h[1]==e[1]:
                    c.guard()
                    try:
                        p.stick('right',0,-1)
                        sleep(.202)
                    finally:p.stick('right',0,0)
                    sleep(.235)
                    v=observe('11againView')
                    if v[5]>.73 and abs(v[6]-640)<6 and 351<=v[7]<=368:
                        e=tap('11extra',v)
                        if not e[1] or e[1]>=4000:return
                    else:p.release('l2')
                else:p.release('l2')
            if n==9 and e[4]==a[4] and not intermission(c.pics[e[0]].bgr):
                sleep(.4)
                h=lock('9again')
                if h[5]>.71 and abs(h[6]-640)<6 and 325<=h[7]<=345:
                    c.guard()
                    try:
                        p.stick('right',0,-1)
                        sleep(.245)
                    finally:p.stick('right',0,0)
                    sleep(.237)
                    v=observe('9againView')
                    e=tap('9extra',v)
                    if not e[1] or e[1]>=4000:return
                else:p.release('l2')
            sleep({4:3.24,5:2.2,6:3.22,8:2.72,9:1.74 if intermission(c.pics[e[0]].bgr) else .44,10:3.07,11:.43,12:.6}[n])
            continue
        for j in range(3):
            if d[5]<.599 or abs(d[6]-640)>30 or abs(d[7]-360)>40:break
            if abs(d[6]-640)<=6 and abs(d[7]-360)<=7:break
            if abs(d[6]-640)<=6 and 7<abs(d[7]-360)<29:
                c.guard()
                try:
                    p.stick('right',0,.67 if d[7]>360 else -.67)
                    sleep(.118+abs(d[7]-360)*.00245)
                finally:p.stick('right',0,0)
                sleep(.233)
            else:
                zoom_tick(p,c,d[6]-640,d[7]-360)
            d=observe(t+'v'+str(j))
        if d[5]<.599 or abs(d[6]-640)>8 or abs(d[7]-360)>8:
            print('offset',d,flush=True)
            return
        e=tap(t+'c',d)
        if n==1 and e[4]!=1 and e[1]==b[1]:return
        if e[1] is None or e[1]<=a[1] or e[1]>=4000:return
        sleep({1:2.16,2:3.38,4:3.24,5:2.2,6:3.22}.get(n,1.52 if n%3==0 else .63))


def run():
    figures()
    c=Session('saloonLive')
    print('run',c.dir.name,flush=True)
    with viewer() as p:
        if p.playing():raise RuntimeError('busy')
        started=False
        try:
            f=capture(p)
            c.pics['before']=f
            sleep(.187)
            second=capture(p)
            if second.key==f.key:
                sleep(.288)
                second=capture(p)
                if second.key==f.key:
                    print('unchanged picture',flush=True)
                    return
            f=second
            c.s.require_retry(f)
            c.guard()
            p.tap('cross',.085)
            started=True
            c.start=ms()
            sleep(3.21)
            prev=None
            start_pose=None
            trimmed=False
            pose_checks=0
            for i in range(199):
                c.guard()
                f=capture(p)
                h=panel(f.bgr)
                if i%24==0:c.pics['start'+str(i)]=f
                if ms()-c.start>14100:
                    c.pics['start_timeout']=f
                    return
                if h.score==0 and h.time_ms and c.s.hud(f):
                    if h.time_ms<55800:
                        c.pics['late']=f
                        return
                    if start_pose is None and pose_checks<2:
                        pose_checks+=1
                        start_pose=saloon(f.gray)
                    if start_pose and not trimmed and h.time_ms>=59990 and (65<abs(start_pose[0])<263 or 41<abs(start_pose[1])<110):
                        trimmed=True
                        x,y=start_pose
                        c.pics['turn']=f
                        c.guard()
                        try:
                            if abs(x)<=65:
                                p.stick('right',float(np.clip(.007*x,-.39,.39)),float(np.sign(y))*.71)
                                sleep(.219)
                            else:
                                p.stick('right',float(np.sign(x))*(.69 if abs(x)<108 else .83),float(np.clip(y*.008,-.46,.46)))
                                sleep(.217 if abs(x)<108 else .254)
                        finally:p.stick('right',0,0)
                        sleep(.285)
                        start_pose=None
                        pose_checks=0
                        continue
                    if prev and 0<prev-h.time_ms<440 and 56000<h.time_ms<60000:
                        c.pics['go']=f
                        print('GO',start_pose,flush=True)
                        if start_pose and abs(start_pose[0])<105 and abs(start_pose[1])<48:
                            sleep(.22)
                            play(c,p)
                        return
                    prev=h.time_ms
                sleep(.021)
        except ValueError as ex:
            print('exit',ex,flush=True)
        finally:
            try:
                if started:
                    p.release_all()
                    finish(c,p)
            finally:
                if started:p.release_all()
                c.save()


if __name__=='__main__':run()
