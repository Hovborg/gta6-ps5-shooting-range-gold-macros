"""Griffin 3-Point Advanced. Frame checks, movement and station transitions."""
from functools import lru_cache
import zlib

from frames import BASE, capture as read_frame, cv, ms, np, sleep
from ui import game_image, similar, contrast, normscore

HALL = '073220_gPointPlay/pause'
HUD = 'naarHunting/065518_GStart'


@lru_cache(maxsize=20)
def source(key):
    return game_image(BASE / (key + '.png'))


def result_pause(f):
    overlay = source('zaPauseEnd1')
    return (similar(f.gray, (16, 17, 273, 184), overlay) > .93
            and similar(f.gray, (25, 200, 189, 438), overlay) > .91
            and similar(f.gray, (966, 663, 1265, 703), overlay) > .91)


def capture(p):
    frame = read_frame(p)
    # Advanced recorded CRC32 on the BGR frame.
    frame.key = zlib.crc32(frame.bgr)
    return frame


def paused(f):
    a=source(HALL)
    return (similar(f.gray,(1082,110,1260,141),a)>.9
            and normscore(contrast(f.gray[157:226,945:1260]),contrast(a[157:226,945:1260]))>.84
            and np.mean(f.gray[170:190,967:997])<=130)


def active(f):
    a=source(HUD)
    return any(all(normscore(contrast(f.gray[y+k:y+27+k,1107:1218]),contrast(a[y:y+27,1120:1215]))>.77 for y in (561,600)) for k in (0,37))


def snap(c,p,tag):
    c.guard()
    f=capture(p)
    c.pics[tag]=f
    c.events.append((tag,round(f.received-c.start),f.key,active(f)))
    return f


def walk(c,p,x,y,t):
    c.guard()
    p.stick('left',x,y)
    try:
        until=ms()+t*1000
        while ms()<until:
            c.guard()
            sleep(min(.04,max(0,(until-ms())*.001)))
    finally:p.stick('left',0,0)


def entry(f):
    a=source('065607_gPointPlay/wait14')
    return (similar(f.gray,(33,245,183,385),a)>.52 and similar(f.gray,(759,246,835,310),a)>.5 or max(similar(f.gray,(514,678,761,705),s) for s in (a,source('065907_gPointPlay/end')))>.54 or (similar(f.gray,(112,645,200,693),a)>.72 and similar(f.gray,(107,572,224,640),a)>.51)) and (np.sum((f.rgb[320:500,485:806,0]>210)&(f.rgb[320:500,485:806,1]<190)&(f.rgb[320:500,485:806,2]>104))>1350)


def dot(f):
    m=cv.inRange(f.rgb[550:706,47:275],(195,61,114),(255,169,215))
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    pts=[(round(x)+47,round(y)+550) for (a,b,w,h,n),(x,y) in zip(st[1:],ce[1:]) if 7<=w<=24 and 7<=h<=24 and n>=38]
    return pts[0] if pts else None


def approach(c,p):
    c.did=True;c.start=ms()
    p.stick('left',-.086,-.996)
    try:
        sleep(.70);p.stick('left',0,-1)
        for k in range(20):
            f=snap(c,p,'walk'+str(k))
            pt=dot(f)
            if pt and active(f):
                dx,dy=pt[0]-160,664-pt[1]
                if dy<=27:break
                sx=np.clip(dx/max(42,dy)*.94,-.44,.44)
                p.stick('left',float(sx),-float(np.sqrt(1-sx*sx)))
            if ms()-c.start>1685:break
            sleep(.076)
    finally:p.stick('left',0,0)
    sleep(.293)
    return snap(c,p,'cross')


def group(f):
    red=cv.inRange(f.rgb[539:699,40:279],(177,0,0),(255,95,107))
    red_count=sum(n for x,y,w,h,n in cv.connectedComponentsWithStats(red)[2][1:] if 4<=w<=46 and 4<=h<=44 and n>=17)
    return active(f) and (similar(f.gray,(562,679,720,704),source('065707_gPointPlay/table6'))>.64 or red_count>49)


def first(c,p,f):
    if not active(f):return
    for i in range(7):
        a=source('065646_gPointPlay/go')
        if group(f):return f
        if similar(f.gray,(542,676,742,705),a)>.53 or similar(f.gray,(466,460,697,490),a)>.58:
            c.guard();p.tap('l1',.084)
            sleep(.59)
            for k in range(14):
                f=snap(c,p,'table'+str(k))
                if group(f):return f
                sleep(.083)
            return
        sleep(.067);f=snap(c,p,'read'+str(i))


def tilt(c,p,y,duration):
    c.guard()
    p.stick('right',0,y)
    try:
        until=ms()+duration*1000
        while ms()<until:
            c.guard();sleep(min(.04,max(0,(until-ms())*.001)))
    finally:p.stick('right',0,0)


def at_second(f):
    a=source('070300_gPointPlay/end')
    return active(f) and normscore(contrast(f.gray[677:706,466:810]),contrast(a[677:706,466:810]))>.69


def collect(c,p,f):
    if not at_second(f):return
    c.guard();p.tap('l1',.084)
    sleep(.675)
    for k in range(17):
        f=snap(c,p,'station'+str(k))
        if group(f):return f
        if k==4 and at_second(f):c.guard();p.tap('l1',.084)
        sleep(.101)


def travel(c,p,f,index):
    if not active(f) or group(f):return
    title=at_second if index==2 else at_third
    print('next station',index)
    c.guard()
    p.stick('left',.759,.651)
    t0=ms()
    try:
        for i in range(24):
            if i==4:p.stick('left',.998,.064)
            if i==9:p.stick('left',.975,-.214)
            sleep(.115);f=snap(c,p,'move%d_%d'%(index,i))
            if not active(f):return
            pos=dot(f)
            if i>9 and (title(f) or pos and pos[0]<(246 if index==3 else 237)):break
            if ms()-t0>2350:break
    finally:p.stick('left',0,0)
    sleep(.346)
    for k in range(4):
        f=snap(c,p,'there%d_%d'%(index,k))
        if not active(f):return
        pos=dot(f)
        print('desk',index,k,title(f),pos)
        if title(f) and ((pos is not None and abs(pos[0]-160)<=40 and pos[1]>=(633 if k>=1 else 638)) or pos is None and k>=1 or k>=3):
            return f
        if pos is None:
            sleep(.2)
            continue
        dx,dy=pos[0]-160,664-pos[1]
        if k==0 and 0<dx<46:dx=max(0,dx-23)
        dist=np.hypot(dx,dy)
        if dist<12:return f
        dur=float(np.clip((dist-11)/59,.224,.692))
        length=.985
        walk(c,p,float(length*dx/dist),float(-length*dy/dist),dur)
        sleep(.317)


def arrows(f):
    r,g,b=cv.split(f.rgb[95:465,205:1095])
    m=cv.inRange(f.rgb[95:465,95:1174],(134,0,0),(255,94,91))
    m=cv.morphologyEx(m,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    pts=[(round(x)+95,round(y)+95) for (a,b,w,h,n),(x,y) in zip(st[1:],ce[1:]) if 7<=w<=35 and 3<=h<=22 and n>=17]
    return pts


def headmark(f,x,y):
    r,g,b=cv.split(f.rgb[y+8:y+61,x-12:x+13].astype(np.int16))
    m=((r>g+18)&(r>b+17)&(g<110)&(r>41)).astype(np.uint8)
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    pts=[(x+round(a)-12,y+8+round(z)) for (u,v,w,h,n),(a,z) in zip(st[1:],ce[1:]) if 2<=w<=14 and 3<=h<=15 and n>=9 and abs(a-12)<8]
    if pts:return pts[0]


def rewards(f,x,y):
    # Screen space of the bright scoring patches on the Advanced cards.
    def lum(h):
        return f.gray[y+h-5:y+h+6,x-5:x+6].mean()
    top=max(lum(24),lum(31),lum(36))
    lower=max(lum(49),lum(61),lum(72),lum(80))
    point=headmark(f,x,y)
    if point and not (19<=point[1]-y<=45):point=None
    if top>128 and top>lower-24:
        if point:return [point]
        if lum(24)>133 and lum(54)>129:return [(x,y+34)]
        return [(x,y+(32 if lum(36)>113 else 26))]
    if lower>118:
        if lum(48)>130 and lum(65)<110:return [(x,y+49)]
        return [(x,y+(61 if lum(48)>124 else 73))]
    if point:return [point]
    return []


@lru_cache(maxsize=1)
def patterns():
    return [(cv.resize(source('073220_gPointPlay/t1_a1')[y-h:y+h+1,x-h:x+h+1],None,fx=s,fy=s,interpolation=cv.INTER_AREA),lo,hi) for x,y,h,lo,hi in [(511,309,14,18,44),(640,361,18,40,94)] for s in (.63,.78,.92,1.07,1.23)]


def patch_score(f,x,y):
    vals=[]
    for ref,lo,hi in patterns():
        h,w=ref.shape;d=w//2
        patch=f.gray[y+lo-d:y+hi+d+1,x-d-8:x+d+9]
        _,score,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(patch,ref,cv.TM_CCOEFF_NORMED))
        if score>.55:vals.append((round(score,2),x+u-8,y+v+lo))
    if vals:return [max(vals)]
    return []


def at_third(f):
    a=source('070527_gPointPlay/end')
    return active(f) and normscore(contrast(f.gray[677:706,447:823]),contrast(a[677:706,447:823]))>.69


def focus(c,p,f):
    if not group(f):return False
    r,g,b=cv.split(f.rgb[26:34,43:199].astype(np.int16))
    ok=np.count_nonzero((b>211)&(b-r>41)&(r>g+13))>=188
    if ok:
        c.guard();p.press('l3')
        try:p.tap('r3',.085)
        finally:p.release('l3')
        print('Focus',int(ms()-c.start))
    return ok


def line(f):
    return active(f) and normscore(contrast(f.gray[675:704,567:717]),contrast(source('070824_gPointPlay/end')[675:704,567:717]))>.73


def cross(c,p,f):
    if not line(f) and not (active(f) and 'fa5' in c.pics and dot(f) and dot(f)[1]>=683 and not arrows(f)):return
    print('finish',dot(f))
    c.guard()
    p.stick('left',.04,.999)
    try:
        for i in range(16):
            sleep(.095);f=snap(c,p,'finish'+str(i))
            if not active(f):break
    finally:p.stick('left',0,0)
    sleep(.36);f=snap(c,p,'after')


def end_screen(f):
    a=source('073922_gPointPlay/end')
    return normscore(contrast(f.gray[72:99,544:742]),contrast(a[72:99,544:742]))>.82


def retry(f):
    a=source('070855_gPointPlay/result')
    return normscore(contrast(f.gray[642:668,1176:1257]),contrast(a[642:668,1176:1257]))>.73


def finish(c,p):
    p.release_all()
    sleep(.24)
    f=snap(c,p,'end')
    if active(f):
        c.guard();p.tap('options',.085);sleep(.97)
        print('paused',paused(snap(c,p,'pause')))
        return
    for i in range(25):
        if (end_screen(f) or ('finish0' in c.pics and retry(f))) and retry(f):
            sleep(.482);f=snap(c,p,'final')
            if end_screen(f) or ('finish0' in c.pics and retry(f)):
                c.guard();p.tap('options',.085);sleep(.98)
                print('result pause',result_pause(snap(c,p,'resultPause')))
                return
        sleep(.177);f=snap(c,p,'result')
