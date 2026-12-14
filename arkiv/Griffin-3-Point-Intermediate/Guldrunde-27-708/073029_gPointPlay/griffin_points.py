"""Griffin 3-Point. PS5 GTA VI story-mode time trial, separate records for each attempt."""
from frames import BASE, capture, cv, ms, np, sleep, viewer
from session import Session
from ui import similar, contrast, normscore, require_griffin_retry
from saloon_play import source, result_pause
import sys

HALL='072158_gPointPlay/pause'
RESTART='naarHunting/072231_GISelect'
HUD='naarHunting/065518_GStart'
def paused(f,restart=False):
    a=source(RESTART if restart else HALL)
    return (similar(f.gray,(1082,110,1260,141),a)>.9
            and normscore(contrast(f.gray[157:226,945:1260]),contrast(a[157:226,945:1260]))>.84
            and (np.mean(f.gray[170:190,967:997])>130)==restart)

def active(f):
    a=source(HUD)
    return any(all(normscore(contrast(f.gray[y+k:y+27+k,1120:1215]),contrast(a[y:y+27,1120:1215]))>.77 for y in (561,600)) for k in (0,37))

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

def start(c,p,mode):
    f=snap(c,p,'before')
    sleep(.32)
    check=capture(p)
    if f.key==check.key:raise ValueError('unchanged picture')
    f=check
    c.guard()
    if mode=='retry':require_griffin_retry(f, 'Intermediate')
    if mode=='entry' and entry(f):return approach(c,p)
    if mode=='resume' and (paused(f) or paused(f,True)):
        p.tap('options',.085);c.did=True;sleep(.685)
        for i in range(32):
            f=snap(c,p,'back')
            if active(f):return f
            sleep(.051)
        return
    if paused(f):
        p.tap('right',.085);sleep(.49);f=snap(c,p,'selected')
    elif result_pause(f) and not paused(f,True):
        c.guard();p.tap('options',.085);sleep(1.05);f=snap(c,p,'prev')
    if end_screen(f) and not retry(f):
        c.guard();p.tap('up',.085);sleep(.56);f=snap(c,p,'footer')
    ready=mode=='menu' and normscore(contrast(f.gray[476:529,980:1253]),contrast(source('naarHunting/065452_GIntMenu')[476:529,980:1253]))>.8
    if not (ready or paused(f,True) or end_screen(f) and retry(f)):
        print('check menu');return
    c.guard();p.tap('cross',.085);c.did=True;c.start=ms()
    sleep(1.45)
    for i in range(74 if ready else 43):
        f=snap(c,p,'wait'+str(i))
        if active(f):return f
        if entry(f):return approach(c,p)
        sleep(.135 if i<26 else .245)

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

def marks(f):
    r,g,b=cv.split(f.rgb[95:510,588:688].astype(np.int16))
    mask=((r>g+18)&(r>b+17)&(g<96)&(r>44)).astype(np.uint8)
    _,_,stats,cen=cv.connectedComponentsWithStats(mask)
    dots=[]
    for (_,_,w,h,n),(x,y) in zip(stats[1:],cen[1:]):
        if 3<=h<=15 and 2<=w<=15 and 9<=n<=100 and abs(x-52)<10:
            dots.append((round(x)+588,round(y)+95))
    return [(x,y) for x,y in dots if any(22<y-g<55 and abs(k-x)<6 for k,g in dots)]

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
    if not active(f) or (group(f) and arrows(f)):return
    title=at_second if index==2 else at_third
    print('next station',index)
    c.guard()
    p.stick('left',.759,.651)
    t0=ms()
    try:
        for i in range(24):
            if i==4:p.stick('left',.998,.064)
            if i==8:p.stick('left',.982,-.186)
            sleep(.115);f=snap(c,p,'move%d_%d'%(index,i))
            if not active(f):return
            pos=dot(f)
            if i>9 and (title(f) or pos and pos[0]<(246 if index==3 else 237)):break
            if ms()-t0>2350:break
    finally:p.stick('left',0,0)
    sleep(.476)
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
        sleep(.373)

def arrows(f):
    r,g,b=cv.split(f.rgb[95:465,205:1095])
    m=cv.inRange(f.rgb[95:465,205:1095],(147,0,0),(255,98,91))
    m=cv.morphologyEx(m,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    pts=[(round(x)+205,round(y)+95) for (a,b,w,h,n),(x,y) in zip(st[1:],ce[1:]) if 7<=w<=35 and 3<=h<=22 and n>=17]
    return pts

from functools import lru_cache

@lru_cache(maxsize=1)
def sprites():
    g=source('071511_gPointPlay/a1')[294:368,617:663]
    return [(cv.resize(g,None,fx=s,fy=s,interpolation=cv.INTER_AREA),s) for s in (.50,.59,.67,.76,.85,.95,1.04,1.15,1.25,1.35,1.45,1.54)]

def plate(f,x,y):
    base=f.gray[y+7:y+132,x-40:x+40]
    pts=[]
    for t,s in sprites():
        h,w=t.shape
        _,v,_,(x1,y1)=cv.minMaxLoc(cv.matchTemplate(base,t,cv.TM_CCOEFF_NORMED))
        px=x1+w//2-40
        py=y1+7+round(50*s)
        if abs(px)<13 and py<104:
            pts.append((round(v,2),x+px,y+py))
    if pts:return max(pts)

def headmark(f,x,y):
    r,g,b=cv.split(f.rgb[y+8:y+61,x-12:x+13].astype(np.int16))
    m=((r>g+18)&(r>b+17)&(g<110)&(r>41)).astype(np.uint8)
    _,_,st,ce=cv.connectedComponentsWithStats(m)
    pts=[(x+round(a)-12,y+8+round(z)) for (u,v,w,h,n),(a,z) in zip(st[1:],ce[1:]) if 2<=w<=14 and 3<=h<=15 and n>=9 and abs(a-12)<8]
    if pts:return pts[0]

def choose(f):
    pts=arrows(f)
    vals=[]
    for x,y in pts:
        if not 125<y<439:continue
        point=plate(f,x,y)
        if point and point[0]>.51:
            v,px,py=point
            red=headmark(f,x,y)
            if red and 20<red[1]-y<57 and abs(red[0]-px)<7:
                r,g,b=cv.split(f.rgb[py-8:py+8,px-7:px+7].astype(np.int16))
                if (r>g+18).sum()<7 and abs(red[1]-360)<abs(py-360)-3:
                    vals.append(red)
                    continue
            vals.append((px,py))
    if vals:return min(vals,key=lambda q: abs(q[0]-640)+.45*abs(q[1]-360))

def sweep(c,p,f,index):
    from hunt_int import zoom_tick
    print('station',index)
    if not group(f):return
    c.guard();p.press('l2')
    sleep(.549)
    try:
        for i in range(1,14):
            f=snap(c,p,'t%d_a%d'%(index,i))
            if not group(f):break
            for j in range(4):
                mark=choose(f)
                if mark is None:
                    markers=arrows(f)
                    if j==1 and markers and min(x for x,y in markers)>630:
                        walk(c,p,-.984,0,.39);sleep(.255)
                    sleep(.1);f=snap(c,p,'miss%d_%d_%d'%(index,i,j))
                    if not group(f):return
                    continue
                x,y=mark
                print(i,j,x,y)
                if abs(x-640)<=(16 if index==1 else 19) and abs(y-360)<=(19 if index==1 else 24):
                    if not group(f):return
                    c.guard();p.tap('r2',.08)
                    sleep(.574 if index==2 else .206)
                    break
                zoom_tick(p,c,x-640,y-360 if abs(y-360)>(14 if index==1 else 24) else 0)
                f=snap(c,p,'tb%d_%d_%d'%(index,i,j))
                if not group(f):return
            else:return
    finally:
        p.release('l2')
    sleep(.095);f=snap(c,p,'clear'+str(index))

def at_third(f):
    a=source('070527_gPointPlay/end')
    return active(f) and normscore(contrast(f.gray[677:706,447:823]),contrast(a[677:706,447:823]))>.69

def distant(f):
    pts=[]
    for x,y in arrows(f):
        if not (123<y<445):continue
        row=f.gray[y+12:y+32,x-5:x+5]
        if np.count_nonzero(row>110)<50:continue
        pts.append((x,y+24))
    if pts:return min(pts,key=lambda v:abs(v[0]-640)+.84*abs(v[1]-360))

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

def three(c,p,f):
    from hunt_int import zoom_tick
    print('station 03')
    if not group(f):return
    c.guard();p.press('l2')
    sleep(.53)
    focus(c,p,snap(c,p,'focus'))
    try:
        for i in range(1,17):
            f=snap(c,p,'fa'+str(i))
            if not group(f):break
            for j in range(6):
                mark=distant(f)
                if mark is None:
                    sleep(.123);f=snap(c,p,'fm%d_%d'%(i,j))
                    if not group(f):return
                    continue
                x,y=mark
                print(i,j,x,y)
                if abs(x-640)<=9 and abs(y-360)<=11:
                    if not group(f):return
                    c.guard();p.tap('r2',.071)
                    sleep(.235)
                    break
                dx,dy=x-640,y-360
                if 23<=abs(dx)<=105 and abs(dy)<.69*abs(dx):dx=round(dx*(.56 if abs(dx)<46 else .75))
                if 8<=abs(dx)<25 and abs(dy)>abs(dx):dx=0 if abs(dx)<11 else round(dx*.58)
                if 24<abs(dx)<70 and .69*abs(dx)<=abs(dy)<.93*abs(dx):dx=round(dx*.85)
                zoom_tick(p,c,dx,dy)
                sleep(.021)
                f=snap(c,p,'fb%d_%d'%(i,j))
                if not group(f):return
            else:return
    finally:
        p.release('l2')

def third(c,p,f):
    if not at_third(f):return
    c.guard();p.tap('l1',.084)
    sleep(.52)
    for k in range(25):
        f=snap(c,p,'desk3_'+str(k))
        if group(f):break
        if k in (0,4,9) and at_third(f):
            c.guard();p.tap('l1',.084)
        sleep(.085)
    if group(f):
        pos=next((dot(c.pics['desk3_'+str(j)]) for j in (3,2,1) if 'desk3_'+str(j) in c.pics and dot(c.pics['desk3_'+str(j)])),None)
        if pos and pos[0]<150:
            walk(c,p,-.97,.1,.326);sleep(.102);f=snap(c,p,'side3')
        return f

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

def play(c,p,f):
    print('go',round(ms()-c.start))
    c.go_at=ms()
    c.pics['go']=f
    if mode=='resume':
        sleep(.42);f=snap(c,p,'reset')
        if line(f):
            cross(c,p,f);return
        idx=int(sys.argv[2])
    else:idx=1
    if idx==1:
        f=first(c,p,f)
        if f is None:return
        tilt(c,p,-.94,.216);sleep(.172)
        f=snap(c,p,'lift')
        if not group(f):return
        sweep(c,p,f,1)
        f=snap(c,p,'after1')

        if not active(f) or (group(f) and arrows(f)):return
        f=travel(c,p,f,2)
        if f is None:return
    if idx<=2:
        if at_second(f):f=collect(c,p,f)
        if f is None or not group(f):return
        sweep(c,p,f,2)
        f=snap(c,p,'after2')
        if not active(f) or (group(f) and arrows(f)):return
        f=travel(c,p,f,3)
        if f is None:return
    if idx==3 and active(f) and not group(f):
        pos=dot(f)
        if pos and 135<pos[0]<185 and 610<pos[1]<643:
            walk(c,p,0,-1,.49);sleep(.432);f=snap(c,p,'closer')
    if at_third(f):f=third(c,p,f)
    if f is not None and group(f):
        three(c,p,f)
        f=snap(c,p,'after3')
        if not line(f) and not group(f):sleep(.208);f=snap(c,p,'late3')
    if f is not None and (line(f) or ('fa5' in c.pics and dot(f) and dot(f)[1]>=683 and not arrows(f))):cross(c,p,f)

def end_screen(f):
    a=source('072323_gPointPlay/end')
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
        if end_screen(f) and retry(f):
            sleep(.482);f=snap(c,p,'final')
            if end_screen(f):
                c.guard();p.tap('options',.085);sleep(.98)
                print('result pause',result_pause(snap(c,p,'resultPause')))
                return
        sleep(.177);f=snap(c,p,'result')

if __name__=='__main__':
    mode=sys.argv[1]
    c=Session('gPointPlay')
    print('run',c.dir.name)
    try:
        with viewer() as p:
            if p.playing():raise RuntimeError('busy')
            try:
                f=start(c,p,sys.argv[1])
                if f is not None:play(c,p,f)
            finally:
                if c.did:
                    p.release_all()
                    try:finish(c,p)
                    finally:p.release_all()
    finally:c.save()
