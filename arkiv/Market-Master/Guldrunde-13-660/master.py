"""GTA VI · Market Master on PS5. Controller access is scoped to the fruit stand."""
from advanced import (cv,np,art,pic,meter,correct_step,fruit_face,sign,board,right_corner,
                      hud,normscore,contrast,similar,ms,sleep,capture,viewer,Session,sys)
from adv_clock import _read_at_threshold
from advanced import colors,faces,display_ms,read_score_from_frame,boxes
from functools import lru_cache

def master_menu(a,selected):
    g=art(a)
    ref=art(pic('masterRestart' if selected else '041902_masterIntro/pause'))
    return (similar(g,(937,156,1262,225),ref)>(.93 if selected else .84) and
            normscore(contrast(g[114:141,1082:1257]),contrast(ref[114:141,1082:1257]))>.92)

def center_stand(a):
    g=art(a)
    ref=art(pic('041932_masterLook/seen'))
    _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[182:426,436:1175],ref[275:331,745:834],cv.TM_CCOEFF_NORMED))
    dx,dy=x-309,y-93
    if score<.84:return False
    return any(normscore(g[t+dy-12:b+dy+12,l+dx-12:r+dx+12],ref[t:b,l:r])>.737 for l,t,r,b in (
        (513,276,570,337),(514,196,599,266),(707,177,827,258)))

def mark_pair(a):
    g=art(a)
    for key,(x,y,r,b),(l,t,k,m),w in (
        ('044646_master/slot10_3',(123,203,222,273),(224,298,303,355),119),
        ('043500_master/slot17_0',(1014,188,1118,266),(1028,299,1162,332),158),
        ('043018_master/slot10_3',(218,226,306,309),(467,220,544,287),179),
        ('042753_master/slot10_3',(124,324,268,355),(122,242,202,280),117),
        ('042851_master/slot12_3',(188,229,290,300),(201,341,293,379),161),
        ('042753_master/slot0_1',(736,216,807,289),(520,281,584,329),166)):
        ref=art(pic(key))
        _,v,_,(x1,y1)=cv.minMaxLoc(cv.matchTemplate(g[y-76:b+76,x-w:r+w],ref[y:b,x:r],cv.TM_CCOEFF_NORMED))
        if v<.8:continue
        x1-=w
        y1-=76
        if normscore(g[t+y1-14:m+y1+14,max(0,l+x1-19):k+x1+19],ref[t:m,l:k])>.667:return True
    return False

def clock(a,scene=True):
    if hud(a) and not hud(a,True):
        if not scene or center_stand(a) or mark_pair(a) or sign.check(a,board())[1]:return display_ms(a)
        return
    if not hud(a,True):return
    gray=a[635:664,1162:1260].min(axis=2)
    readings=[_read_at_threshold(gray,i,meter._references()[1][0]) for i in (176,187,203)]
    t=readings[0]
    if t is None or readings.count(t)<2 or t>=25000:return
    if t<15000:
        ref=art(pic('041902_masterIntro/g13'))
        if normscore(contrast(art(a)[671:698,1159:1231]),contrast(ref[671:698,1159:1231]))<.949:return
    if scene and not (center_stand(a) or right_corner(a) or mark_pair(a) or sign.check(a,board())[1]):return
    return t

# Stored fruit sprites from the earlier Market challenges and timed camera changes.
sequence=[(1,0,0,0,0),(7,.37,.796,-.235,.147),
          (4,.70,-.966,.024,.205),(8,.014,-.94,.31,.217),
          (9,.32,.82,-.31,.159),(1,.028,-.97,.068,.294),
          (6,0,.998,.119,.486),(8,.02,.982,-.024,.257),
          (4,.141,-.92,-.25,.221),(10,.025,-.92,.025,.181),
          (6,.94,.993,.165,.503),(5,.033,.959,-.085,.233),
          (4,.118,-.98,-.211,.294),(7,.02,-.955,.161,.204),
          (10,.05,-.998,.008,.475),(4,.023,-.946,.236,.18),
          (5,.015,-.976,.131,.271),(0,1.355,-.955,.303,.228)]

def step_ok(a,n):
    if not hud(a):return False
    counts=read_score_from_frame(a)
    if n==17:
        g=art(a)
        edge=contrast(g[20:39,1210:1237])
        known=max(normscore(edge,contrast(art(pic(name))[20:39,1210:1237])) for name in (
                '043500_master/slot17_0','043429_master/after4','043429_master/end','040653_adv/slot0_2'))
        if not hud(a,True):
            return known>.87 and normscore(contrast(g[598:622,1218:1254]),contrast(art(pic('043500_master/slot17_3'))[598:622,1218:1254]))>.9
        return (counts.upper_right==17 or (counts.upper_right is None and known>.875)) and counts.bullseyes is not None and 1<=counts.bullseyes<=17
    if counts.upper_right==17-n and (counts.bullseyes is None or counts.bullseyes<=n):return True
    if n==16:
        g=art(a)
        edge=contrast(g[20:39,1210:1237])
        exact=max(normscore(edge,contrast(art(pic(name))[20:39,1210:1237])) for name in (
            '043252_master/slot16_1','043102_master/end','043102_master/slot16_1','043102_master/slot16_0'))
        if exact>.896 and hud(a,True):
            s=read_score_from_frame(a)
            if s.bullseyes is not None and 0<=s.bullseyes<=16 and s.upper_right in (1,None):return True
        if exact>.896 and not hud(a,True) and normscore(contrast(g[598:622,1218:1254]),contrast(art(pic('043205_master/slot16_0'))[598:622,1218:1254]))>.9:return True
    if n==16 and not hud(a,True):
        g=art(a)
        reference=art(pic('043205_master/slot16_0'))
        if (normscore(contrast(g[20:39,1210:1237]),contrast(reference[20:39,1210:1237]))>.82 and
            normscore(contrast(g[598:622,1218:1254]),contrast(reference[598:622,1218:1254]))>.9):return True
    if not hud(a,True):
        a=a.copy()
        a[555:589,1090:1260]=a[592:626,1090:1260].copy()
    if correct_step(a,n):return True
    if n==16:
        s=read_score_from_frame(a)
        if s.bullseyes is None or s.bullseyes>16 or s.upper_right is not None:return False
        ref=art(pic('043102_master/slot16_1'))
        return normscore(contrast(art(a)[20:39,1210:1237]),contrast(ref[20:39,1210:1237]))>.924
    return False

@lru_cache(maxsize=18)
def recorded(n):
    entries=[
       ('slot0_1',639,350),('043623_master/slot1_3',641,360),('slot2_1',646,359),
       ('slot3_0',648,368),('slot4_2',636,355),('slot5_2',636,356),
       ('slot6_0',644,367),('slot7_0',642,365),('slot8_2',639,363),
       ('slot9_2',637,358),('slot10_1',634,361),('slot11_0',632,350),
       ('slot12_1',634,359),('slot13_2',638,364),('slot14_2',641,362),
       ('043102_master/slot15_2',638,360),('043429_master/slot16_1',637,355),
       ('043500_master/slot17_0',639,341)]
    key,x,y=entries[n]
    if '/' not in key:key='043337_master/'+key
    _,_,w,h=boxes[sequence[n][0]]
    area=pic(key)[y-h//2:y+h//2,x-w//2:x+w//2]
    return colors(area)

def find_fruit(a,n):
    ref=recorded(n)
    region=colors(a[277:445,545:735])
    _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,ref,cv.TM_CCOEFF_NORMED))
    own=round(v,3),545+x+ref.shape[1]//2,277+y+ref.shape[0]//2
    if n==15 and v<.84:
        alt=colors(pic('044318_master/slot15_5')[341:385,618:646])
        _,u,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,alt,cv.TM_CCOEFF_NORMED))
        if u>.815 and u>v:return round(u,3),559+x,299+y
    if n==1 and v<.84:
        alt=colors(pic('044126_master/slot1_5')[349:375,628:658])
        _,u,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,alt,cv.TM_CCOEFF_NORMED))
        if u>.815 and u>v:return round(u,3),560+x,290+y
    if v>=.873:return own
    if n in (6,10,14):
        region=colors(a[226:472,412:866])
        res=[]
        for pat in faces(sequence[n][0]):
            _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,pat,cv.TM_CCOEFF_NORMED))
            res.append((round(v,3),412+x+pat.shape[1]//2,226+y+pat.shape[0]//2))
        return max(*res,own)
    return max(own,fruit_face(a,sequence[n][0],n!=1))

def shift(p,c,x,y,seconds):
    c.guard()
    try:
        p.stick('right',float(x),float(y))
        sleep(seconds)
    finally:p.stick('right',0,0)
    sleep(.161)

def nudge(p,c,x,y):
    if abs(x)>=72:
        dx=np.sign(x)*.97
        dy=np.sign(y)*min(.38,1.15*abs(y)/abs(x)) if abs(y)>8 else 0
        dur=.142+.00094*abs(x) if abs(x)<170 else .204+.00059*abs(x)
    elif abs(x)>7:
        dx=np.sign(x)*(.91 if abs(x)>=28 else .75)
        dy=np.sign(y)*min(.57,abs(y)*.031) if abs(y)>6 else 0
        dur=.109+.00187*abs(x) if abs(x)<25 else .119+.00136*abs(x)
    else:
        dx=0
        dy=np.sign(y)*.855
        dur=.118+.00292*abs(y) if abs(y)<16 else .211+.0018*(abs(y)-16)
    shift(p,c,dx,dy,dur)

def row(p,c,start,stop):
    c.guard()
    p.press('l2')
    sleep(.47)
    for n in range(start,stop):
        template,wait,x,y,duration=sequence[n]
        if n>start:
            sleep(wait)
            if duration:shift(p,c,x,y,duration)
            if duration>=.29:sleep(.067)
        limit=10 if template in (0,1,5,6,8,11,12) else 7
        adjustments=0
        goal_y=363 if template==4 else 359
        for i in range(8):
            c.guard()
            f=capture(p)
            key='slot%d_%d'%(n,i)
            c.pics[key]=f
            a=f.bgr
            t=clock(a)
            v,x,y=find_fruit(a,n)
            step=step_ok(a,n)
            c.events.append([key,t,v,x,y,round(f.received-c.start)])
            print(key,t,v,x,y,step,flush=True)
            if n==17 and np.count_nonzero(a[357:362,637:642].min(axis=2)>175)<2:
                sleep(.079)
                continue
            if t is None or not step or t<=0 or v<.784 or abs(y-358)>59 or abs(x-640)>143:
                if i>=5 or not hud(a):return
                sleep(.115)
                continue
            if abs(x-640)<=limit and abs(y-goal_y)<=limit and (template!=4 or abs(x-640)+abs(y-goal_y)<=10):
                if ms()-f.received>98:continue
                c.guard()
                p.tap('r2',.074)
                sleep(.054)
                c.pics['post'+str(n)]=capture(p)
                break
            if adjustments>=4:return
            nudge(p,c,x-640,y-goal_y)
            adjustments+=1
        else:return
    for i in range(5):
        sleep(.36)
        c.pics['after'+str(i)]=capture(p)

def run(start=0,retry=True,stop=None):
    c=Session('master')
    if stop is None:stop=len(sequence)
    for k in range(start,stop):find_fruit(pic('041932_masterLook/seen'),k)
    clock(pic('041932_masterLook/again'))
    correct_step(pic('041248_adv/slot0_0'),0)
    with viewer() as p:
        if p.playing():raise RuntimeError('busy')
        f=capture(p)
        c.pics['before']=f
        if retry and master_menu(f.bgr,False):
            c.guard()
            p.tap('right',.08)
            sleep(.42)
            f=capture(p)
        if not (master_menu(f.bgr,True) or (not retry and master_menu(f.bgr,False))):
            print('Different menu')
            c.save()
            return
        try:
            c.guard()
            p.tap('cross' if retry else 'options',.08)
            c.start=ms()
            sleep(2.77 if retry else .81)
            last=None
            for i in range(260 if retry else 17):
                c.guard()
                f=capture(p)
                t=clock(f.bgr,False)
                if i%24==0:c.pics['wait'+str(i)]=f
                if t is not None and 0<t<(2500 if retry else 37500) and last is not None and 0<t-last<360:
                    c.pics['go']=f
                    row(p,c,start,stop)
                    break
                last=t
                if ms()-c.start>11950:break
                sleep(.026)
        finally:
            p.release_all()
            sleep(.48)
            f=capture(p)
            c.pics['end']=f
            for _ in range(5):
                if not hud(f.bgr):break
                last=clock(f.bgr,False)
                sleep(.082)
                f=capture(p)
                t=clock(f.bgr,False)
                if last is not None and t is not None and 0<t-last<300:
                    c.guard()
                    p.tap('options',.08)
                    sleep(.9)
                    f=capture(p)
                    c.pics['pause']=f
                    print('paused',master_menu(f.bgr,False))
                    break
            c.save()

if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2]=='retry')
