"""GTA VI Market Advanced. Use only its own pause menu and fruit artwork."""
from fruit import *
from session import Session
from adv_clock import advanced_ms
sys.path.insert(0,str(ROOT/'work/fruitprogress'))
from market_advanced_score import read_score_from_frame

@lru_cache(maxsize=32)
def pic(name):
    a=cv.imread(str(BASE/(name+'.png')))
    if a is None:raise FileNotFoundError(name)
    return a

def ready(a):
    g=art(a)
    ref=art(pic('advancedStage2'))
    return (similar(g,(941,156,1262,225),ref)>.94 and
            normscore(contrast(g[114:141,1082:1257]),contrast(ref[114:141,1082:1257]))>.89)

def paused(a):
    ref=art(pic('034020_avant/pause'))
    g=art(a)
    return (similar(g,(14,133,335,189),ref)>.93 and
            normscore(contrast(g[110:213,1070:1256]),contrast(ref[110:213,1070:1256]))>.86)

def hud(a,medal=False):
    g=art(a)
    _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(contrast(g[548:632,1090:1220]),
                                  contrast(icons()[560:585,1120:1212]),cv.TM_CCOEFF_NORMED))
    return score>.745 and x in (20,30) and (y==12 or (not medal and y in (49,50)))

def opening_clock(a):
    """Only for the camera transition after selecting the Advanced restart menu."""
    if not hud(a,True):return
    if similar(art(a),(1163,669,1258,697),art(pic('034724_adv/after3')))<.947:return
    from adv_clock import _read_at_threshold
    gray=a[635:664,1162:1260].min(axis=2)
    top=[_read_at_threshold(gray,i,meter._references()[1][0]) for i in (176,187,203)]
    if top[0] is not None and top.count(top[0])>=2 and 0<=top[0]<2300:return top[0]

def display_ms(a):
    """Only for transitions, never to accept a fruit."""
    if not hud(a):return
    j=int(not hud(a,True))
    from adv_clock import _read_at_threshold
    gray=a[635+j*36:664+j*36,1162:1260].min(axis=2)
    top=[_read_at_threshold(gray,i,meter._references()[1][j]) for i in (176,187,203)]
    if top[0] is None or top.count(top[0])<2:return
    if j and 20000<=top[0]<59900:return top[0]
    if j==0 and 12000<=top[0]<20000 and sign.check(a,board())[1]:return top[0]
    if j==0 and top[0]<12000 and similar(art(a),(1163,669,1258,697),art(pic('034724_adv/after3')))>.922:return top[0]

def correct_step(a,n):
    s=read_score_from_frame(a)
    if n==0 and s.upper_right is None and s.bullseyes==0 and hud(a,True):
        area=contrast(art(a)[20:39,1210:1237])
        if max(normscore(area,contrast(art(pic(m))[20:39,1210:1237])) for m in ['040653_adv/slot0_2','040653_adv/end','040351_adv/slot0_2'])>.925:return True
    if s.upper_right is None and hud(a,True):
        from market_advanced_score import _UPPER_DIGITS,_UPPER_TENS,_white,_similarity,_PLUS
        if max(_similarity(_white(a[22:35,1244:1256],k),_PLUS) for k in (141,150,159))<.58:return False
        tens,units=divmod(17-n,10)
        mask=_white(a[22:35,1213:1222],185)
        if (_similarity(mask,_UPPER_TENS)<.84 if tens else mask.sum()>15):return False
        digit=_white(a[22:35,1224:1233],185)
        scores=sorted([(_similarity(digit,d),i) for i,d in enumerate(_UPPER_DIGITS)])
        if scores[-1][1]!=units or scores[-1][0]<.86 or scores[-1][0]-scores[-2][0]<.035:return False
    elif s.upper_right!=17-n:return False
    if s.bullseyes is not None:return 0<=s.bullseyes<=n
    b=a.copy()
    reads=[]
    for k in (152,161,173):
        b[564:583,1227:1253]=np.where((a[564:583,1227:1253].min(axis=2)>=k)[:,:,None],255,0)
        reads.append(read_score_from_frame(b).bullseyes)
    return any(i is not None and 0<=i<=n and reads.count(i)>=2 for i in reads)

def right_corner(a):
    g=art(a)
    ref=art(pic('041333_adv/slot12_1'))
    _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[98:300,507:824],ref[158:240,597:699],cv.TM_CCOEFF_NORMED))
    dx,dy=x-90,y-60
    if score>.865 and normscore(g[215+dy:281+dy,441+dx:544+dx],ref[228:268,454:531])>.77:return True
    if score>.85 and normscore(g[282+dy:341+dy,225+dx:317+dx],ref[293:330,236:306])>.817:return True
    ref=art(pic('035108_adv/after3'))
    _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[102:307,503:834],ref[156:249,591:695],cv.TM_CCOEFF_NORMED))
    if score<.84:return False
    dx,dy=x-88,y-54
    return normscore(g[214+dy:277+dy,452+dx:541+dx],ref[223:268,461:532])>.764

def elapsed(a):
    if not hud(a,True):return
    value=meter._read_timer(a,*meter._references()[:2])
    market=right_corner(a) or sign.check(a,board())[1] or (meter._is_market(a,sunny_scenes()) and meter._is_market(a,meter._references()[2]))
    if value is not None and market:return value
    if value is None and market:
        h,d,r=meter._references()
        gray=a[635:664,1162:1260].min(axis=2)
        from adv_clock import _read_at_threshold
        top=[_read_at_threshold(gray,i,d[0]) for i in (176,187,203)]
        if top[0] is not None and top.count(top[0])>=2 and 0<=top[0]<20000:
            if top[0]<12000 and similar(art(a),(1163,669,1258,697),art(pic('034724_adv/after3')))<.80:return advanced_ms(a)
            if hud(a,True):return top[0]
    return advanced_ms(a)

boxes=[(639,341,54,59),(747,330,56,76),(568,352,30,44),(829,332,31,26),(911,328,29,44),
       (735,363,56,84),(849,385,57,58),(613,348,30,27),(727,361,55,59),
       (604,349,32,33),(707,340,36,49),(761,348,58,80),(839,369,57,58),
       (617,345,29,30),(544,346,32,33)]
def source(n):
    x,y,w,h=boxes[n]
    key='034724_adv/after3' if n>=7 else '034405_advpart/next' if n>=5 else '034204_adv/slot2_1' if n==2 else '034020_avant/seen'
    if n==9:key='034838_adv/after3'
    if n>=10:key='034903_adv/after3' if n<12 else '034903_adv/end'
    if n>=13:key='035108_adv/after3'
    return pic(key)[y-h//2:y+h//2,x-w//2:x+w//2]

def colors(a):
    b,g,r=cv.split(a.astype('float32'))
    return np.clip((r-g)/np.maximum(r+g,45),-.32,.38)

@lru_cache(maxsize=24)
def faces(n):
    section=colors(source(n))
    return [cv.resize(section,None,fx=s,fy=s) for s in (.94,1.,1.08)]

def fruit_face(a,n,wide=False):
    left,top,right,bottom=(579,300,701,414) if not wide and n in (2,3,7,9,13,14) else (507,250,777,445)
    if not wide and n in (0,5,6,8,11,12):left,top,right,bottom=546,263,736,446
    region=colors(a[top:bottom,left:right])
    results=[]
    for template in faces(n):
        _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,template,cv.TM_CCOEFF_NORMED))
        results.append((round(score,3),x+left+template.shape[1]//2,y+top+template.shape[0]//2))
    return max(results)

@lru_cache(maxsize=24)
def variants(n):
    x,y,w,h=boxes[n]
    crop=art(source(n))
    crops=[crop]
    if n==2:crops.append(art(pic('035431_adv/end'))[329:373,634:664])
    if n==1:crops.append(art(pic('040036_adv/slot0_0'))[297:373,612:668])
    if n==5:crops.append(art(pic('035608_adv/slot5_1'))[323:407,621:677])
    if n==3:crops.append(art(pic('035959_adv/slot0_0'))[325:351,694:724])
    if n==4:crops.append(art(pic('035959_adv/end'))[312:356,751:779])
    if n in (0,1,3):
        x,y={0:(529,336),1:(638,326),3:(709,327)}[n]
        crops.append(art(pic('035400_adv/slot0_0'))[y-h//2:y+h//2,x-w//2:x+w//2])
        x,y={0:(527,357),1:(635,345),3:(706,346)}[n]
        if n!=0:crops.append(art(pic('035519_adv/slot0_0'))[y-h//2:y+h//2,x-w//2:x+w//2])
        x,y={0:(643,362),1:(752,351),3:(832,351)}[n]
        crops.append(art(pic('035927_adv/slot0_2'))[y-h//2:y+h//2,x-w//2:x+w//2])
    return [cv.resize(section,None,fx=s,fy=s) for section in crops for s in (.91,.965,1.,1.05,1.12)]

def icon(a,n):
    left,right=(310,948) if n in (0,5,6,8,10,11,12) else (494,773)
    roi=art(a[260:454,left:right])
    results=[]
    for template in variants(n):
        _,val,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(roi,template,cv.TM_CCOEFF_NORMED))
        results.append((round(val,3),left+x+template.shape[1]//2,260+y+template.shape[0]//2))
    return max(results)

def origin(a):
    g=art(a)
    ref=art(pic('034724_adv/slot0_0'))
    _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[109:358,343:866],ref[192:275,499:644],cv.TM_CCOEFF_NORMED))
    if score<.74:return
    dx,dy=x-156,y-83
    _,check,_,(x2,y2)=cv.minMaxLoc(cv.matchTemplate(g[33:274,602:1129],ref[111:196,772:881],cv.TM_CCOEFF_NORMED))
    if check>.66 and abs(x2-170-1.15*dx)<15 and abs(y2-78-dy)<15:
        return 532+round(dx*.898),351+round(dy*.94)

def first_row(a):
    p,x,y=fruit_face(a,0)
    if p>.827:
        r,b,c=fruit_face(a,1)
        if r>.82 and abs(b-x-108)<9 and abs(c-y+11)<9:return True
    q,x,y=icon(a,0)
    if q>.76 and abs(x-640)<86:return True
    r,b,c=icon(a,1)
    s,e,f=icon(a,3)
    return q>.56 and r>.82 and s>.80 and abs(b-x-108)<10 and abs(e-b-71)<8 and abs(c-y+12)<9

def left_end(a):
    r,b,c=fruit_face(a,1)
    s,e,f=fruit_face(a,3,True)
    if r>.81 and s>.766 and abs(e-b-71)<7 and abs(f-c)<9 and abs(b-640)<45 and abs(c-344)<39:
        return b-108,c+11
    r,b,c=fruit_face(a,2)
    if r>.81 and s>.78 and abs(e-b-73)<7 and abs(f-c-10)<8 and abs(b-640)<45 and abs(c-349)<39:
        return b-108,c+18
    r,b,c=icon(a,1)
    if r>.75 and abs(b-640)<45 and abs(c-344)<39:
        q,x,y=icon(a,0)
        if q>.58 and abs(b-x-108)<9 and abs(c-y+11)<8:return b-108,c+11
    s,e,f=icon(a,3)
    if s>.81 and abs(e-711)<42 and abs(f-345)<36:
        q,x,y=icon(a,0)
        if q>.56 and abs(e-x-179)<8 and abs(y-f-10)<10:return x,y
    if r>.745 and s>.749 and abs(e-b-71)<7 and abs(f-c)<9 and abs(b-640)<45 and abs(c-344)<39:
        return b-108,c+11

def play(c,p,start,stop):
    def snap(key,n):
        c.guard()
        f=capture(p)
        a=f.bgr
        c.pics[key]=f
        t=elapsed(a)
        v,x,y=fruit_face(a,n)
        if v<.815 or abs(x-640)>61 or abs(y-358)>43:
            w,b,d=icon(a,n)
            if w>v or v<.728 or abs(x-640)>61:v,x,y=w,b,d
        c.events.append([key,t,v,x,y,round(f.received-c.start)])
        print(key,t,v,x,y)
        return f,t,v,x-640,y-358
    c.guard()
    p.press('l2')
    sleep(.468)
    if start==0:
        deadline=ms()+1100
        while ms()<deadline:
            c.guard()
            g=capture(p)
            if origin(g.bgr) or left_end(g.bgr) or first_row(g.bgr):break
            sleep(.036)
    for n in range(start,stop):
        if n>start:
            dx,dy,dur=[None,(.948,-.28,.254),(-.50,-.32,.099),(.953,.22,.205),(.956,.076,.208),
                       (-.96,.095,.204),(.964,.348,.266),(-.755,-.41,.14),(.975,.19,.257),(-.89,-.39,.162),
                       (.946,-.24,.197),(.945,.15,.187),(.96,.39,.244),(-.79,-.67,.164),(-.952,0,.203)][n]
            if n==5:sleep(.815)
            if n==10:sleep(.83)
            if n in (2,7,9,13):sleep(.419)
            try:
                c.guard()
                p.stick('right',dx,dy)
                sleep(dur)
            finally:p.stick('right',0,0)
            sleep(.173)
        for i in range(4):
            f,t,v,x,y=snap('slot%d_%d'%(n,i),n)
            if n==14 and i==0 and (v<.826 or abs(x)>42 or t is None):
                sleep(.126)
                f,t,v,x,y=snap('final_check',n)
            if i==0 and n in (2,7,9,13) and (v<.816 or abs(x)>46):
                sleep(.23)
                f,t,v,x,y=snap('clear%d'%n,n)
                if v<.73 or abs(x)>50 or abs(y)>35:
                    sleep(.195)
                    f,t,v,x,y=snap('clearb%d'%n,n)
            if t is None or t<=0:
                sleep(.06)
                f,t,v,x,y=snap('clock%d_%d'%(n,i),n)
                if t is None or t<=0:return
            if n==0 and i==0:
                pos=origin(f.bgr) or left_end(f.bgr)
                if pos and abs(pos[0]-640)>16:
                    x,y=pos[0]-640,pos[1]-358
                    v=max(v,.72)
                elif t<970:
                    sleep((1015-t)*.001)
                    f,t,v,x,y=snap('shown0',n)
                    if t is None:return
            if t>19600 or v<(.71 if n in (0,3,5,7,10) else .625) or abs(x)>(285 if n in (0,5,6,8,10,11,12) else 76) or abs(y)>54:return
            limit=7 if n in (2,3,4,7,9,10,13,14) else 10
            if abs(x)<=limit and abs(y)<=limit+1:break
            if i>=3:return
            if abs(x)>=72:
                dx=np.sign(x)*.97
                dy=np.sign(y)*min(.32,1.15*abs(y)/abs(x)) if abs(y)>8 else 0
                dur=.142+.00094*abs(x) if abs(x)<170 else .204+.00059*abs(x)
                if n==0:
                    dy=np.clip((y-22)*.016,-.43,.33)
                    dur=.253+(abs(x)-111)*.00096
            elif abs(x)>limit:
                dx=np.sign(x)*(.91 if abs(x)>=28 else .75)
                dy=np.sign(y)*min(.55,abs(y)*.027) if abs(y)>6 else 0
                dur=.109+.00187*abs(x) if abs(x)<25 else .119+.00136*abs(x)
            else:
                dx=0
                dy=np.sign(y)*.845
                dur=.118+.00292*abs(y) if abs(y)<16 else .195+.0018*(abs(y)-16)
            c.guard()
            try:
                p.stick('right',float(dx),float(dy))
                sleep(dur)
            finally:p.stick('right',0,0)
            sleep(.175)
        if t is None or t<=0 or not correct_step(f.bgr,n) or ms()-f.received>98:return
        c.guard()
        p.tap('r2',.08)
        sleep(.061)
        post=capture(p)
        c.pics['post'+str(n)]=post
        if post.key==f.key or elapsed(post.bgr) is None:
            sleep(.055)
            post=capture(p)
            c.pics['postb'+str(n)]=post
            if post.key==f.key or elapsed(post.bgr) is None:return
    for i in range(4):
        sleep(.37)
        c.pics['after'+str(i)]=capture(p)

def run(start=0,stop=4,retry=True):
    c=Session('adv')
    for k in range(start,stop):
        variants(k)
        faces(k)
    correct_step(pic('041248_adv/slot0_0'),0)
    elapsed(pic('034020_avant/seen'))
    with viewer() as p:
        if p.playing():raise RuntimeError('busy')
        f=capture(p)
        c.pics['before']=f
        if retry and paused(f.bgr):
            p.tap('right',.08)
            sleep(.415)
            f=capture(p)
        if not (ready(f.bgr) or (not retry and paused(f.bgr))):
            print('Different menu')
            c.save()
            return
        try:
            c.guard()
            p.tap('cross' if retry else 'options',.08)
            c.start=ms()
            sleep(2.84 if retry else .99)
            last=None
            for i in range(270 if retry else 16):
                c.guard()
                f=capture(p)
                a=f.bgr
                t=display_ms(a)
                if t is None:t=elapsed(a)
                if i%18==0:c.pics['wait'+str(i)]=f
                if t is not None and 0<t<(2400 if retry else 18000):
                    if last is not None and 0<t-last<360:
                        c.pics['go']=f
                        play(c,p,start,stop)
                        break
                last=t
                if ms()-c.start>11950:break
                sleep(.018)
        finally:
            p.release_all()
            sleep(.43)
            g=capture(p)
            c.pics['end']=g
            for attempt in range(5):
                last=display_ms(g.bgr)
                if last is None and not hud(g.bgr):break
                sleep(.067)
                current=capture(p)
                now=display_ms(current.bgr)
                if last is not None and now is not None and 0<now-last<270 and current.key!=g.key:
                    c.guard()
                    p.tap('options',.08)
                    sleep(.89)
                    menu_img=capture(p)
                    c.pics['pause']=menu_img
                    print('paused',paused(menu_img.bgr) or ready(menu_img.bgr))
                    break
                g=current
            c.save()

if __name__=='__main__':run(int(sys.argv[1]),15,sys.argv[2]=='retry')
