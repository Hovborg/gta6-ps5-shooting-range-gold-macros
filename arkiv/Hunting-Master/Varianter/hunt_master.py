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
    bright=art(pic('085506_huntMasterPlay/end'))
    sunrise=art(pic('085506_huntMasterPlay/h26'))
    latest=art(pic('085607_huntMasterPlay/h3'))
    east=art(pic('085607_huntMasterPlay/h11'))
    effect=art(pic('085607_huntMasterPlay/alignmentLost'))
    dawn=art(pic('091114_huntMasterPlay/h25'))
    day=art(pic('090521_huntMasterPlay/h11'))
    far=art(pic('091605_huntMasterPlay/h79'))
    sun=art(pic('091605_huntMasterPlay/alignmentLost'))
    highlight=art(pic('091948_huntMasterPlay/alignmentLost'))
    corner=art(pic('092554_huntMasterPlay/alignmentLost'))
    high_noon=art(pic('094311_huntMasterPlay/alignmentLost'))
    noon_l=art(pic('095308_huntMasterPlay/alignmentLost'))
    return [(noon_l[151:225,833:919],456,183),(high_noon[199:276,263:347],427,173),(corner[196:267,265:356],422,175),(day[205:272,733:819],551,164),(highlight[160:235,795:886],455,155),(far[167:244,231:316],467,146),(sun[183:260,272:356],469,148),(dawn[181:250,887:974],544,172),(latest[153:231,715:806],538,172),(east[196:273,494:579],549,164),(effect[151:225,811:903],454,153),(left[142:218,795:888],440,149),(sunrise[150:224,810:902],440,149),(bright[178:246,904:987],545,170)]+[(src[t:b,l:r],l-137,t+23) for l,t,r,b in [(589,178,673,239),(683,154,773,223),(534,196,622,277)]]

def align(g):
    locked=matching_logs(g)
    if locked is not None:return 1.,*locked
    votes=[]
    for ref,ox,oy in fixed():
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[48:405,80:1160],ref,cv.TM_CCOEFF_NORMED))
        z=x+80-ox
        w=y+48-oy
        if v>.892 and -380<z<436 and -152<w<152:return round(v,3),z,w
        if v>.846 and -380<z<436 and -152<w<152:
            if any(abs(u-z)+abs(a-w)<=7 and abs(ox-l)>66 for u,a,l in votes):
                return round(v,3),z,w
            votes.append((z,w,ox))
    return max(sunny_board(g))

def stage_tiles(g,z,w):
    out=[]
    for x,y in [(438,187),(494,149),(566,186),(518,220),(613,148)]:
        patch=g[y+w:y+w+59,x+z:x+z+63]
        if patch.shape==(59,63) and patch.std()>6:
            out.append((patch.copy(),x,y))
    return out

def match_tiles(g,tiles):
    matches=[]
    for patch,ox,oy in tiles:
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[50:410,130:1154],patch,cv.TM_CCOEFF_NORMED))
        z=x+130-ox
        w=y+50-oy
        if v<.815 or not (-348<z<429 and -145<w<144):continue
        matches.append((v,z,w))
        zone=[r for r in matches if abs(r[1]-z)<=8 and abs(r[2]-w)<=5]
        if len(zone)>=3 and max(zone)[0]>.865:
            return round(max(zone)[0],3),int(np.median([r[1] for r in zone])),int(np.median([r[2] for r in zone]))
    return None

def confirmed(options,z,w):
    # Agreement of different variants in the same fixed set of arcade slots.
    result=list(options)
    by_type=lambda j: 1 if j in BIG else 2 if j in SMALL else 3 if j in BEAR else 4
    for v,x,y,j in sorted(options,reverse=True):
        if v<.612:break
        if v>=.805:continue
        family=by_type(j)
        u,b=x-z,y-w
        if not (296<=u<=880 and 295<=b<=425):continue
        if family==1 and not 379<b<422:continue
        if family==2 and not 330<b<370:continue
        if family==3 and not 299<b<346:continue
        if family==4 and not 298<b<354:continue
        nearby={m for s,r,t,m in options if s>=.527 and abs(r-x)<6 and abs(t-y)<6 and by_type(m)==family}
        if len(nearby)>=(3 if v>=.75 else 5):
            result.append((.806,x,y,j))
    return result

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
            patch('082959',38,645,357,36,101,-28,149,483,323),
            patch('084026',179,945,329,34,83,-8,150,651,313),
            patch('083806',171,990,338,34,85,-8,151,651,313),
            patch('084026',59,940,346,40,107,-13,152,646,326),
            patch('084253',59,971,347,40,107,-13,153,674,330),
            patch('084253',188,637,372,31,86,-6,154,584,311)]

def extra_icons(g,z,w):
    out=[]
    for ref,dx,dy,j,l,t in additional_refs():
        u=l+z
        v=t+w
        spread=127 if j in (143,144,146,147,148,149) else 55
        x1=max(377,u-spread-dx)
        y1=max(119,v-24-dy)
        x2=min(1100,u+spread+dx)
        y2=min(493,v+24+ref.shape[0]-dy)
        if x2-x1<ref.shape[1] or y2-y1<ref.shape[0]:continue
        region=g[y1:y2,x1:x2]
        _,value,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,ref,cv.TM_CCOEFF_NORMED))
        if value<(.856 if j==140 else .796):continue
        xx=x1+x+dx
        yy=y1+y+dy
        out.append((round(value,3),xx,yy,'R' if j==140 else 'B',j))
    return out

@lru_cache(maxsize=1)
def line_templates():
    templates=[]
    for src,rx,ry,side,up,slots,limit,j in [
        ('094155_huntMasterPlay/h159',665,319,19,10,[(665,317),(645,315)],.49,171),
        ('092201_huntMasterPlay/h119',646,314,18,9,[(645,315),(675,315)],.399,171),
        ('091741_huntMasterPlay/h137',593,323,23,10,[(595,322)],.46,172),
        ('095156_huntMasterPlay/h59',689,342,22,17,[(674,343),(692,342),(482,343),(310,341),(838,343)],.53,173),
        ('093754_huntMasterPlay/h83',830,336,23,14,[(830,336),(852,336),(865,336)],.53,173),
        ('092813_huntMasterPlay/h71',308,340,26,17,[(313,340),(334,340),(485,343),(687,343),(843,342),(862,342)],.575,173)]:
        g=art(pic(src))
        q,z,w=align(g)
        x=z+rx
        y=w+ry
        template=edges(g)[y-up:y+24,x-side:x+side].copy()
        templates.append((template,side,up,slots,limit,j))
    return templates

def line_art(g,z,w):
    out=[]
    for temp,s,u,slots,lim,j in line_templates():
        for rx,ry in slots:
            l=z+rx-12-s
            r=z+rx+12+s
            t=w+ry-10-u
            b=w+ry+10+24
            if l<247 or r>1098 or t<154 or b>485:continue
            zone=edges(g[t-5:b+5,l-5:r+5])[5:-5,5:-5]
            _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(zone,temp,cv.TM_CCOEFF_NORMED))
            if v>=lim:
                out.append((round(v,3),l+s+x,t+u+y,'R',j))
    return out

@lru_cache(maxsize=1)
def seventh_icons():
    refs=[]
    for src,x,y in [('094444_huntMasterPlay/h55',666,385),('085741_huntMasterPlay/h47',644,366),('093038_huntMasterPlay/h60',651,368),('092700_huntMasterPlay/h41',None,None),('093908_huntMasterPlay/h47',657,365)]:
        g=art(pic(src))
        q,z,w=align(g)
        x=x or z+530
        y=y or w+343
        refs.append(edges(g)[y-34:y+5,x-17:x+11].copy())
    return refs

def seven(g,z,w):
    l=z+530-17-12
    t=w+343-34-12
    if not (320<l<1050 and 163<t<410):return []
    area=edges(g[t-5:t+68,l-5:l+57])[5:-5,5:-5]
    best=max((cv.minMaxLoc(cv.matchTemplate(area,m,cv.TM_CCOEFF_NORMED))[1::2] for m in seventh_icons()))
    v,(x,y)=best
    if v>=.72:return [(round(v,3),x+l+17,y+t+34,'S',76)]
    return []

def round_markers(a,z,w):
    # Bonus badges on the verified Hunting Master arcade board only.
    x0=max(318,z+425)
    y0=max(154,w+276)
    part=a[y0:min(484,w+365),x0:min(1115,z+739)]
    if not part.size:return []
    b,g,r=cv.split(part.astype('int16'))
    mask=np.uint8(((r-b>32)&(r>1.55*g)&(r>58))|((r-b>21)&(r>1.86*g)&(r>40)))
    cont,_=cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
    result=[]
    for c in cont:
        x,y,l,h=cv.boundingRect(c)
        u=x+x0+l//2
        v=y+y0+h//2
        area=cv.contourArea(c)
        if not (17<=l<=44 and 14<=h<=38 and .85<=l/h<1.53 and area>=.5*l*h):continue
        if not 298<v-w<345 or min(abs(u-z-j) for j in (484,524,587,650,675))>26:continue
        if h<21 and l<24 and (v-w>321 or area<155):continue
        if abs(u-z-565)<9 and v-w<311:continue
        if l>=34 and h>=29 and abs(u-z-590)<22:j=157
        elif h<=20 and l<24:j=156
        else:j=155
        result.append((.96,u,v,'B',j))
    return result

def desired(item,extra):
    _,x,y,k,j=item
    if k=='B' and extra<2:return x,y-29
    if k=='S':
        return (x-15,y-8) if j in TINY else (x-20,y-9)
    if k=='L':return x-32,y-(4 if j==70 else 16)
    return x,y

def preference(item,extra,t,score,num):
    _,x,y,k,j=item
    if k=='S' and j in TINY and 38200<t<49400:return x-18,y-8
    if k=='L' and 17000<t<31200:return x-32,y-18
    if k=='B' and (num==1 or t<1700 or score>=9500):return x,y
    if k=='B' and t>45500 and score<800 and j not in (143,144,146,150,151,154,156):
        return (x,y-39) if extra<4 else (x,y)
    if k=='B' and j in (143,144,146,150,151,154,156) and t<4110:return x,y
    if k=='B' and 18000<t<29100 and score>=3400 and j not in (143,144,146,150,151,154,156):
        if extra<2:return x,y-45
        if extra<3 and t>20700:return x,y-28
        return x,y
    if k=='B' and (j in (141,142,145,157) or (j==155 and 10700<t<15900)) and score>=6400 and t>8400:
        if extra<2:return x,y-55
        if extra<3 and t>10300:return x,y-30
        return x,y
    return desired(item,extra)

def intermission(count,num,t,score,refreshes):
    if not num or num>5:return False
    if refreshes==0:return count>=13 and 33200<t<41100 and score>=1550
    return refreshes==1 and count>=27 and 12800<t<23300 and score>=4850

def waiting_view(previous,t,z):
    if not previous or previous[2]!='R' or not 0<=previous[3]-t<960:return None
    home=(640-previous[0],360-previous[1])
    return home if abs(z-home[0])>38 else None

def focus_ui(t,count,score,kind,rx,num):
    if not num or not score:return 0
    if 46200<t<52400 and count>=6 and kind=='L' and rx<388:return 1
    if 32000<t<41400 and count>=10 and kind=='R':return 2
    if 4500<t<12700 and count>=23 and kind in ('S','R'):return 3
    return 0

def series(c,p,snap,seconds=75,win=10000):
    line_templates()
    seventh_icons()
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
    focus_active=0
    anchors=[]
    used=set()
    refresh=False
    refreshes=0
    pending=0
    ready=0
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
        if h.time_ms<=460:
            sleep(.93)
            return
        if h.time_ms>60000:return
        if h.score>=win:
            sleep(h.time_ms/1000+.1)
            return
        match=match_tiles(f.gray,anchors) if anchors and focus_active else None
        q,z,w=match or align(f.gray)
        if q<.84:
            c.pics['alignmentLost']=f
            if count==0 and ms()-start<1800:
                sleep(.07)
                continue
            if count==0 or (ms()-last_motion>1600 and (not focus_active or ms()-focus_active>1850)):
                print('no arcade reference',q)
                return
            sleep(.066)
            continue
        slow=bool(focus_active) and (tinted(a) or ms()-focus_active<1100)
        if focus_active and ms()-focus_active>4000:
            focus_active=0
            if slow:
                slow_game(p,c)
                sleep(.41)
                continue
        markers=round_markers(a,z,w)
        icons=candidates(confirmed(c.matcher(f.gray,slow),z,w),z,w)+extra_icons(f.gray,z,w)
        if 38800<h.time_ms<49000 and 6<=count<=14 and not any(op[3]=='S' and abs(op[1]-z-530)<21 for op in icons):
            icons.extend(seven(f.gray,z,w))
        if h.time_ms<43500:
            for visible in line_art(f.gray,z,w):
                _,u,v,_,code=visible
                if code==171 and not 26000<h.time_ms<38300:continue
                if code==172 and not 13300<h.time_ms<26800:continue
                if code==173 and not (31000<h.time_ms<43500 or h.time_ms<13700):continue
                if not any(abs(x-u)<30 and abs(y-v)<26 for _,x,y,k,j in icons):
                    icons.append(visible)
        if markers:
            icons=markers+[item for item in icons if item[3]!='B' or all(abs(item[1]-b[1])>32 for b in markers)]
        t=h.time_ms
        tag='h'+str(n)
        n+=1
        num=_upper_right(a)
        if num==0:refresh=True
        if pending and num and num>5:
            pending=0
            ready=ms()+510
            refreshes+=1
        if pending and ms()-pending>2650:
            pending=0
            refreshes+=1
        if refresh and num and num>5:
            refresh=False
            refreshes+=1
            ready=ms()+430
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
            if k=='S' and 40500<t<47000 and abs(x-z-530)<25 and not extra_pos and credited and credited[-1][2]=='R':d-=355
            if k=='R' and t<13000 and (not extra_pos or extra_pos[2]-t>1300):d-=400
            if j in (141,142,145):d-=45
            if last_choice and k==last_choice[2] and abs(x-z-last_choice[0])<36 and abs(y-w-last_choice[1])<35 and last_choice[3]-t<1200:d-=165
            if extra_pos and k=='B' and abs(x-z-extra_pos[0])<28:d-=300
            return d-value*40
        options=sorted(filter(available,icons),key=cost)
        value,x,y,k,j=item=options[0] if options else (0.,0,0,'-',-1)
        c.events.append((tag,h.score,h.multiplier,t,q,z,w,value,x,y,j,k,num))
        if getattr(c,'ranked',False) and ((count<3 and t<52700) or (h.score<550 and t<46000) or (h.score<1600 and t<31500)):
            c.retry_ok=True
            return
        if not options:
            if extra_pos and t>extra_pos[2]-930:
                sleep(.032)
                continue
            if n%4==0:c.pics[tag]=f
            if (getattr(c,'ranked',False) and t<45800 and h.score<775 and count>=6 and not focus_active):
                c.retry_ok=True
                return
            if (not focus_active and not pending and not refresh and intermission(count,num,t,h.score,refreshes)
                and credited and ((refreshes==0 and credited[-1][2]=='R') or (refreshes==1 and credited[-1][2] in ('R','S')))):
                c.guard()
                c.pics['gap'+str(count)]=f
                pending=ms()
                p.tap('square',.095)
                print('gap',count,num,t,flush=True)
                sleep(.183)
                continue
            follow=waiting_view(last_choice,t,z)
            if follow and ms()-last_motion>170:
                zoom_tick(p,c,z-follow[0],w-follow[1])
                last_motion=ms()
                last_shift=ms()
                continue
            if count==0 and t>55800:
                home_z,home_w=167,-27
            elif count==1 and t>54000:
                home_z,home_w=60,14
            elif count==2 and t>52500:
                home_z,home_w=130,40
            elif count==3 and t>50500:
                home_z,home_w=150,71
            elif 4<=count<=9 and 45800<t<53500 and credited and credited[-1][2]=='B':
                home_z,home_w=352,-21
            elif 9<=count<=11 and 41100<t<48500:
                home_z,home_w=125,42
            elif 11<=count<=16 and 32300<t<41100:
                home_z,home_w=(92 if ms()-last_win<1330 else 263,22) if not credited or credited[-1][2]!='R' else (156,28)
            else:
                home_z,home_w=248,11
            if ms()-last_motion>370 and ms()-last_win>115 and ms()-last_shift>1230 and (abs(z-home_z)>56 or abs(w-home_w)>44):
                last_shift=ms()
                shift(p,c,max(-378,min(378,z-home_z)),max(-75,min(75,w-home_w)))
                last_motion=ms()
            else:sleep(.025)
            continue
        c.pics[tag]=f
        if k=='B' and extra and extra_pos and (abs(x-z-extra_pos[0])>50 or abs(y-w-extra_pos[1])>32):
            extra=0
            extra_pos=None
        group=focus_ui(t,count,h.score,k,x-z,num)
        if group and group not in used and not focus_active and not refresh and not pending and ms()>ready and a[30,78 if group==1 else 99,0]>194:
            used.add(group)
            last_choice=(x-z,y-w,k,t)
            anchors=stage_tiles(f.gray,z,w)
            focus_active=ms()
            slow_game(p,c)
            sleep(.375)
            print('focus',group,t,flush=True)
            continue
        u,v=preference(item,extra,t,h.score,num)
        dx=u-640
        dy=v-360
        last_choice=(x-z,y-w,k,t)
        tol=11 if k=='B' and extra<2 else 8 if k in ('B','L') else 7 if k=='R' else 5
        if k=='B' and extra>=2:tol=11
        if k=='B' and t>45500 and h.score<800 and extra<4:tol=13
        if k=='B' and v==y:tol=9
        if k=='S' and j not in TINY:tol=6
        if k=='L' and j!=70:tol=9
        if k=='B' and j in (143,144,146,150,151,154,156):tol=7
        if k=='L' and y-w>385 and x-z<365:tol=8
        if k=='B' and v==y and j==155:tol=9
        if k=='B' and v!=y and j==155:tol=14
        if k=='S' and t<30000:tol=5
        if k=='L' and 17000<t<31200:tol=7
        if k=='S' and j in TINY and 38200<t<49400:tol=5
        if k=='B' and h.score>=9400 and j in (143,144,146,150,151,154,156):tol=7
        if k=='B' and j==155 and v!=y and 30000<t<41000:tol=13
        if k=='R' and count==2 and j in (11,37,56,66,67,79,109):
            tol=8 if abs(dy)<=6 else 7
        if k=='B' and t>46500 and extra<2 and v!=y and abs(dx)<=12 and 25<y-360<57:tol=18
        if k=='B' and t>46500 and v==y:tol=9
        if k=='B' and v!=y and 20100<t<29100 and h.score>=3400 and extra>=2:tol=8
        if k=='B' and v!=y and 20100<t<29100 and h.score>=3400 and extra<2:
            tol=11
        if k=='B' and v==y and 17600<t<30600 and extra>=2 and abs(dx)<9 and dy>0:tol=12
        if k=='B' and t>46500 and extra in (2,3) and h.score<600:
            dy+=16
            tol=11 if abs(dy)<=8 else 8
        if k=='B' and t>46500 and extra<2 and v!=y and h.score<500:
            dy-=6
            tol=14 if abs(dy)<=13 else 12
        if abs(dx)>tol or abs(dy)>tol:
            zoom_tick(p,c,round(dx*1.35) if slow else dx,round(dy*1.32) if slow else dy)
            last_motion=ms()
            continue
        if refresh or pending or ms()<ready or num==0 or ms()-last_win<35 or ms()-f.received>152:
            sleep(.047)
            continue
        c.guard()
        p.tap('r2',.065)
        count+=1
        if slow:
            sleep(.115)
            slow_game(p,c)
            focus_active=0
        sleep(.254)
        after,r=snap('win'+str(count-1))
        if r.score is None or r.score<=h.score:
            sleep(.083)
            after,r=snap('delay'+str(count))
            if r.score is None:return
        if _upper_right(after.bgr)==0:refresh=True
        if r.score<=h.score:
            credited.append((x-z,y-w,k,t))
            strikes+=1
            if strikes>=2 or (getattr(c,'ranked',False) and h.time_ms>23000 and ((h.multiplier and r.multiplier and r.multiplier<h.multiplier) or (k=='B' and t>28000))):
                c.retry_ok=True
                return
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
