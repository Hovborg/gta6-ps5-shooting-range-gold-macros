"""Fictional GTA VI Story Mode / Hunting Master. Only the verified challenge screen."""
from hunt_int import *
from hunting_sticks import wait as sleep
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

@lru_cache(maxsize=1)
def midday_refs():
    result=[]
    for fn,z,w in [('031752_huntMasterPlay/alignmentLost',214,-45),
                   ('032509_huntMasterPlay/alignmentLost',165,-3),
                   ('031840_huntMasterPlay/alignmentLost',405,-20),
                   ('031936_huntMasterPlay/alignmentLost',369,-24),
                   ('031840_huntMasterPlay/h15',-84,28),
                   ('031226_huntMasterPlay/h199',52,57),
                   ('030926_huntMasterPlay/h147',35,22),
                   ('031521_huntMasterPlay/h219',-72,5),
                   ('030125_huntMasterPlay/h35',412,-34)]:
        g=art(pic(fn))
        x,y=(533,155) if z<320 else (418,157)
        patch=g[y+w:y+w+76,x+z:x+z+88]
        result.append((patch.copy(),x,y,z))
    return result

def midday(g):
    for ref,ox,oy,start in midday_refs():
        left=max(55,start+ox-149)
        area=g[38:373,left:min(1186,start+ox+149+88)]
        if min(area.shape)<88:continue
        q,(x,y)=cv.minMaxLoc(cv.matchTemplate(area,ref,cv.TM_CCOEFF_NORMED))[1::2]
        if q>=(.922 if start==214 else .898) and abs(38+y-oy)<143 and -292<x+left-ox<429:
            return round(q,3),x+left-ox,38+y-oy

@lru_cache(maxsize=1)
def morning_logs():
    countdown=art(pic('024505_huntMasterPlay/h0'))
    edge=art(pic('025709_huntMasterPlay/alignmentLost'))
    right=art(pic('025913_huntMasterPlay/alignmentLost'))
    f=art(pic('022254_huntMasterPlay/alignmentLost'))
    b=art(pic('022412_huntMasterPlay/h12'))
    side=art(pic('022754_huntMasterPlay/alignmentLost'))
    west=art(pic('023458_huntMasterPlay/alignmentLost'))
    return [(countdown[222:280,478:540],415,165),
            (countdown[202:260,735:797],672,145),
            (edge[139:217,788:879],415,151),
            (right[152:229,242:341],495,143),
            (west[194:273,711:798],359,183),
            (b[187:265,602:701],541,178),(b[167:244,435:527],374,158),
            (side[134:222,803:897],423,139),
            (f[68:142,634:730],575,179),(f[53:127,532:628],473,164)]


def align(g):
    sun=midday(g)
    if sun:return sun
    locked=matching_logs(g)
    if locked is not None:return 1.,*locked
    votes=[]
    for i,(ref,ox,oy) in enumerate((*morning_logs(), *fixed())):
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[48:405,80:1160],ref,cv.TM_CCOEFF_NORMED))
        z=x+80-ox
        w=y+48-oy
        if i<2 and not -108<z<316:continue
        if i==2 and z<280:continue
        if i==3 and z>-155:continue
        if v>.892 and -380<z<436 and -152<w<152:return round(v,3),z,w
        if v>.846 and -380<z<436 and -152<w<152:
            if any(abs(u-z)+abs(a-w)<=7 and abs(ox-l)>66 for u,a,l in votes):
                return round(v,3),z,w
            votes.append((z,w,ox))
    result=max(sunny_board(g))
    if result[0]>=.84:return result
    points=[]
    for ref,ox,oy in morning_logs()[:2]+morning_logs()[5:7]+morning_logs()[8:9]:
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[48:405,80:1160],ref,cv.TM_CCOEFF_NORMED))
        z,w=x+80-ox,y+48-oy
        if v<.701 or not (-295<z<429 and -145<w<144):continue
        points.append((z,w,ox,v))
        votes=[p for p in points if abs(p[0]-z)<7 and abs(p[1]-w)<6]
        if len(votes)>=3 and max(p[2] for p in votes)-min(p[2] for p in votes)>=108 and max(p[3] for p in votes)>.775:
            return .85,int(np.median([p[0] for p in votes])),int(np.median([p[1] for p in votes]))
    return result

def opening_align(g):
    preview=art(pic('031650_huntMasterPlay/preview'))
    region=g[53:299,672:1190]
    template=preview[117:200,845:953]
    q,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,template,cv.TM_CCOEFF_NORMED))[1::2]
    if q>.85 and x>104:return round(q,3),min(420,412+x-173),-35+y-64
    return align(g)

def stage_tiles(g,z,w):
    out=[]
    # Pointteksten dækker midten. Bevar uafhængige felter i begge sider.
    for x,y in [(395,156),(335,148),(590,110),(340,211),(420,154),
                (384,225),(685,135),(438,187),
                (494,149),(566,186),(518,220),(613,148)]:
        patch=g[y+w:y+w+59,x+z:x+z+63]
        if patch.shape==(59,63) and patch.std()>6:
            out.append((patch.copy(),x,y))
    return out

def nearby_logs(g,previous):
    if not previous:return None
    z,w,tiles=previous
    positions=[]
    for patch,x,y in tiles:
        l=max(0,z+x-36)
        t=max(0,w+y-28)
        window=g[t:w+y+87,l:z+x+99]
        if window.shape[0]<59 or window.shape[1]<63:continue
        _,v,_,(u,b)=cv.minMaxLoc(cv.matchTemplate(window,patch,cv.TM_CCOEFF_NORMED))
        if v<.91:continue
        a,h=l+u-x,t+b-y
        if not (-348<a<429 and -145<h<144):continue
        positions.append((v,a,h))
        ok=[r for r in positions if abs(r[1]-a)<=3 and abs(r[2]-h)<=3]
        if len(ok)>=3:
            return (round(min(ok)[0],3), int(np.median([p[1] for p in ok])),
                    int(np.median([p[2] for p in ok])))
    return None


def reacquire(g,previous):
    # Efter en stor drejning giver perspektivet en forskydning. Mål igen
    # fra banens kendte punkter, før vi bruger den forrige udsigt som reserve.
    point=align(g)
    if point[0]>=.84 or not previous:return point
    return match_tiles(g,previous[2]) or point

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
        edge=267 if j in BIG and value>=.835 and 372<y-w<426 else 285
        if value<.805 or not edge<x-z<896 or not 267<y-w<445:continue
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

def opening_three(g,z,w):
    # Samme tredje plads. Kontroller kun dens afgrænsede felt i morgenlys.
    left,top=z+415,w+280
    a=g[top:top+84,left:left+80]
    if a.shape!=(84,80):return None
    for key,u,v in [('022639',635,351),('022754',639,352)]:
        template=art(pic(key+'_huntMasterPlay/h11'))[v-19:v+19,u-18:u+18]
        value,(x,y)=cv.minMaxLoc(cv.matchTemplate(a,template,cv.TM_CCOEFF_NORMED))[1::2]
        if value>=.71:return round(value,3),left+x+18,top+y+19,'R',109


def middle_row(g,z,w):
    template=art(pic('022903_huntMasterPlay/h53'))[331:369,704:740]
    left,top=z+546,w+282
    a=g[top:top+84,left:left+84]
    if a.shape!=(84,84):return None
    value,(x,y)=cv.minMaxLoc(cv.matchTemplate(a,template,cv.TM_CCOEFF_NORMED))[1::2]
    if value>=.745:return round(value,3),left+x+18,top+y+19,'R',98


def overlapping_row(g,z,w):
    a=art(pic('023237_huntMasterPlay/h63'))
    l=max(280,z+411)
    t=max(140,w+289)
    region=g[t:w+407,l:min(z+799,1070)]
    if region.shape[0]<50 or region.shape[1]<40:return []
    out=[]
    for u,v,kind,j in [(790,369,'R',43),(834,381,'S',101)]:
        tpl=a[v-31:v+19,u-19:u+19]
        q,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,tpl,cv.TM_CCOEFF_NORMED))[1::2]
        if q>=.78:out.append((round(q,3),x+l+19,y+t+31,kind,j))
    return out


def crossing(g,z,w,t):
    if not (32900<t<41800 or 1600<t<15200):return None
    tpl=art(pic('024832_huntMasterPlay/h63'))[340:380,579:621]
    top=max(150,w+312)
    left=max(302,z+247)
    area=g[top:top+78,left:min(1100,z+914)]
    if min(area.shape)<42:return None
    q,(x,y)=cv.minMaxLoc(cv.matchTemplate(area,tpl,cv.TM_CCOEFF_NORMED))[1::2]
    if q>=.78:return round(q,3),left+x+21,top+y+22,'R',43


@lru_cache(maxsize=1)
def late_rows():
    return [(art(pic('023708_huntMasterPlay/h'+str(i)))[y-21:y+20,x-20:x+20],
             left,right,top,bottom)
            for i,x,y,left,right,top,bottom in [
                (167,618,387,529,646,284,366),
                (191,875,340,529,646,284,366),
                (247,644,353,255,867,296,380)]]

@lru_cache(maxsize=1)
def centre_rows():
    return [(art(pic('024012_huntMasterPlay/h'+str(i)))[y-18:y+18,x-16:x+16],
             x0,y0,earliest,latest,kind,j)
            for i,x,y,x0,y0,earliest,latest,kind,j in [
                (119,637,352,686,318,33300,25400,'R',100),
                (135,638,346,593,323,29500,17500,'R',98),
                (171,1000,367,737,360,33000,9700,'S',101)]] + [
                (art(pic('030926_huntMasterPlay/h147'))[330:366,618:650],596,325,24600,8800,'R',99),
                (art(pic('030926_huntMasterPlay/h179'))[330:366,640:672],596,325,24600,8800,'R',99),
                (art(pic('025913_huntMasterPlay/h112'))[336:374,600:650],686,319,35100,24900,'R',107),
                (art(pic('025913_huntMasterPlay/h139'))[384:449,907:985],694,405,30600,17900,'L',102),
                (art(pic('025709_huntMasterPlay/alignmentLost'))[354:419,622:700],301,405,53200,44000,'L',102),
                (art(pic('030125_huntMasterPlay/h35'))[338:403,652:730],292,408,53200,46000,'L',102)]

def fixed_slots(g,z,w,t):
    for template,x0,y0,earliest,latest,kind,j in centre_rows():
        if not latest<t<earliest:continue
        dx,dy=(39,45) if kind=='L' else (25,21) if j==107 else (16,18)
        x=z+x0-dx-39
        y=w+y0-dy-18
        if not 193<x<1050 or not 112<y<440:continue
        area=g[y:y+template.shape[0]+36,x:x+template.shape[1]+78]
        v,(a,b)=cv.minMaxLoc(cv.matchTemplate(area,template,cv.TM_CCOEFF_NORMED))[1::2]
        if v>=.76:yield round(v,3),x+a+dx,y+b+dy,kind,j


def late_matches(g,z,w,t):
    if not 3600<t<31500:return []
    out=[]
    for template,x1,x2,y1,y2 in late_rows():
        if x1==255 and t>13900:continue
        l=max(294,z+x1)
        b=max(135,w+y1)
        area=g[b:min(475,w+y2),l:min(1085,z+x2)]
        if area.shape[0]<41 or area.shape[1]<40:continue
        v,(x,y)=cv.minMaxLoc(cv.matchTemplate(area,template,cv.TM_CCOEFF_NORMED))[1::2]
        if v>=.76:out.append((round(v,3),x+l+20,y+b+21,'R',98))
    return out


def ordinary_points(delta,factor):
    # 125 er altid det lille ×5-trin. Spillet kan skjule faktoren i lyst vejr.
    return delta in (25,50,75,125) or (delta==100 and factor==4)

def edge_error(k,j,dx,dy):
    if k=='L' and j!=70:
        return (dx < -6 or dy < -8 or abs(dx)+abs(dy)>14)
    if k=='S' and j not in TINY:
        return dx < -4 or dy < -4 or (dx<=-3 and dy<=-3 and dx+dy<-6)
    return False


def round_markers(a,z,w,bright=False,far_right=False):
    # Bonus badges on the verified Hunting Master arcade board only.
    x0=max(318,z+425)
    y0=max(154,w+276)
    part=a[y0:min(484,w+365),x0:min(1115,z+739)]
    if not part.size:return []
    b,g,r=cv.split(part.astype('int16'))
    mask=np.uint8(((r-b>32)&(r>1.55*g)&(r>58))|((r-b>21)&(r>1.86*g)&(r>40)))
    if bright:mask=np.uint8((r-b>36)&(r>1.97*g)&(r>70))
    cont,_=cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
    result=[]
    for c in cont:
        x,y,l,h=cv.boundingRect(c)
        u=x+x0+l//2
        v=y+y0+h//2
        area=cv.contourArea(c)
        large=abs(u-z-590)<33 and v-w>320 and area>=.61*l*h and l>=37
        if not (17<=l<=(48 if large else 44) and 14<=h<=(44 if large else 38) and .85<=l/h<(1.63 if large else 1.53) and area>=.5*l*h):continue
        slots=(484,524,587,650,675,701) if far_right else (484,524,587,650,675)
        if not 298<v-w<(352 if large or (far_right and u-z>669) else 345) or (not large and min(abs(u-z-j) for j in slots)>26):continue
        if not bright and l>27 and v-w<307 and u-z>630 and np.median((r-g)[y+h//3:y+2*h//3,x+l//3:x+2*l//3])<34:continue
        if h<21 and l<24 and (v-w>321 or area<155):continue
        if abs(u-z-565)<9 and v-w<311:continue
        if large or (l>=34 and h>=29 and abs(u-z-590)<22):j=157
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
    if k=='B' and j in (141,142,145,157) and t<8800:return x,y
    if k=='B' and t>45500 and score<800 and j not in (143,144,146,150,151,154,156):
        if extra>=3 and num is not None and num<=9 and t<51100:return x,y
        return (x,y-39) if extra<4 else (x,y)
    if k=='B' and j in (143,144,146,150,151,154,156) and t<4110:return x,y
    if k=='B' and 18000<t<29100 and score>=3400 and j not in (143,144,146,150,151,154,156):
        if extra<2:return x,y-45
        if extra<4 and t>20700:return x,y-28
        return x,y
    if k=='B' and 30800<t<38100 and score>=1650 and num and num>=2 and j in (155,157):
        if extra<2:return x,y-44
        if extra<4 and t>32100:return x,y-27
        return x,y
    if k=='B' and (j in (141,142,145,157) or (j==155 and 10700<t<15900)) and score>=6400 and t>8400:
        if extra<2:return x,y-55
        if extra<4 and t>10300:return x,y-30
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
    if 48500<t<52400 and count>=6 and kind=='L' and rx<388:return 1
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
    previous_logs=None
    used=set()
    read_panel=getattr(c,'read_panel',read_hud)
    refresh=False
    refreshes=0
    pending=0
    ready=0
    while ms()<start+seconds*1000:
        c.guard()
        f=capture(p)
        a=f.bgr
        h=read_panel(a)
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
        local=late_reference(f.gray,h.time_ms) or nearby_logs(f.gray,previous_logs)
        match=local
        if not match and anchors and focus_active:
            match=match_tiles(f.gray,anchors)
        q,z,w=match or (opening_align(f.gray) if not count and not previous_logs else in_phase(f.gray,previous_logs,h.time_ms))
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
        if not local:
            previous_logs=(z,w,stage_tiles(f.gray,z,w))
        slow=bool(focus_active) and (tinted(a) or ms()-focus_active<1100)
        if focus_active and ms()-focus_active>4000:
            focus_active=0
            if slow:
                slow_game(p,c)
                sleep(.41)
                continue
        markers=round_markers(a,z,w,True) or round_markers(a,z,w)
        icons=candidates(confirmed(c.matcher(f.gray,slow),z,w),z,w)+extra_icons(f.gray,z,w)
        if count in (2,3) and 52700<h.time_ms<56900 and not any(op[3]=='R' for op in icons):
            third=opening_three(f.gray,z,w)
            if third:icons.append(third)
        if 38800<h.time_ms<49000 and 6<=count<=14 and not any(op[3]=='S' and abs(op[1]-z-530)<21 for op in icons):
            icons.extend(seven(f.gray,z,w))
        if 43200<h.time_ms<48000 and 5<=count<=13:
            row=middle_row(f.gray,z,w)
            if row and not any(op[3]=='R' and abs(op[1]-row[1])<20 for op in icons):
                icons.append(row)
        if 37850<h.time_ms<41800:
            for other in overlapping_row(f.gray,z,w):
                if not any(op[3]==other[3] and abs(op[1]-other[1])<20 for op in icons):
                    icons.append(other)
        row=crossing(f.gray,z,w,h.time_ms)
        if row and not any(op[3]=='R' and abs(op[1]-row[1])<20 for op in icons):
            icons.append(row)
        for row in late_matches(f.gray,z,w,h.time_ms):
            if not any(op[3]=='R' and abs(op[1]-row[1])<20 for op in icons):
                icons.append(row)
        for row in fixed_slots(f.gray,z,w,h.time_ms):
            if not any(abs(op[1]-row[1])<20 and abs(op[2]-row[2])<26 for op in icons):
                icons.append(row)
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
        if 11000<h.time_ms<16150:
            icons=[item for item in icons if item[3]!='S']+late_small(f.gray,z,w,h.time_ms)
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
            ready=ms()+320
        if extra_pos and t<extra_pos[2]-3150:
            extra=0
            extra_pos=None
        def available(item):
            if item[3]=='L' and 43900<t<54000 and any(row[2]=='L' and row[3]<54000 for row in credited):return False
            if item[3]=='L' and t>54200 and any(row[2]=='L' for row in credited):return False
            _,x,y,k,j=item
            if k=='R' and abs(x-z-588)<28 and 41300<t<43200:return False
            for pos in credited[-5:]:
                v,u,key,at=pos
                if k==key and k!='B' and 0<=at-t<1150 and abs(x-z-v)<88:return False
                if k==key and 0<=at-t<1050 and abs(x-z-v)<32 and abs(y-w-u)<28:return False
            return True
        def cost(item):
            value,x,y,k,j=item
            u,v=desired(item,extra)
            d=abs(u-640)+abs(v-360)
            if k=='B':d-=170
            if k=='S' and 10800<t<17800 and not extra_pos:d-=840
            if k=='B' and j==157 and 7800<t<15500:d-=240
            if k=='R' and 6500<t<13800 and not extra_pos and not any(opt[4]==157 for opt in icons):d-=460
            if k=='S' and 40500<t<47000 and abs(x-z-530)<25 and not extra_pos and credited and credited[-1][2]=='R':d-=355
            if k=='R' and t<13000 and (not extra_pos or extra_pos[2]-t>1300):d-=160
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
                and credited and ((refreshes==0 and (credited[-1][2]=='R' or num==1 and t<39000)) or (refreshes==1 and credited[-1][2] in ('R','S')))):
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
            elif 4<=count<=9 and 48000<t<53500 and credited and credited[-1][2]=='B':
                home_z,home_w=352,-21
            elif 6<=count<=11 and 41100<t<48500:
                home_z,home_w=(54,37) if t>44800 else (125,42)
            elif 11<=count<=16 and 32300<t<41100:
                home_z,home_w=(92 if ms()-last_win<1330 else 263,22) if not credited or credited[-1][2]!='R' else (156,28)
            elif 21000<t<30500 and credited and credited[-1][2]=='R' and abs(credited[-1][0]-594)<22:
                home_z,home_w=-40,-34
            else:
                home_z,home_w=248,11
            if ms()-last_motion>370 and ms()-last_win>115 and ms()-last_shift>1230 and (abs(z-home_z)>56 or abs(w-home_w)>44):
                last_shift=ms()
                shift(p,c,max(-378,min(378,z-home_z)),max(-75,min(75,w-home_w)))
                last_motion=ms()
            else:sleep(.025)
            continue
        if extra_pos and k!='B' and t>extra_pos[2]-615:
            sleep(.026)
            continue
        c.pics[tag]=f
        if k=='B' and extra and extra_pos and (abs(x-z-extra_pos[0])>50 or abs(y-w-extra_pos[1])>32):
            extra=0
            extra_pos=None
        group=focus_ui(t,count,h.score,k,x-z,num)
        if group==1 or (group and k=='R' and abs(x-640)<=7 and abs(y-360)<=7):group=0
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
        if k=='B' and t>46500 and extra>=3 and count==6 and credited:
            if credited[-1][3]-t>3510 or y<382 or abs(x-640)>9:u,v=x,y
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
        if k=='B' and t>46500 and extra in (2,3) and h.score<600 and v!=y:
            dy+=16
            tol=11 if abs(dy)<=8 else 8
        if k=='B' and t>46500 and extra<2 and v!=y and h.score<500:
            dy-=6
            tol=14 if abs(dy)<=13 else 12
        if k=='B' and j==157 and v!=y and abs(dx)<13 and 23<y-360<64:tol=max(tol,abs(dx),abs(dy))
        if k=='B' and v==y and t<5000:tol=10 if dx*dx+dy*dy<=105 else 7
        if k=='B' and v!=y and t>31000 and extra<2 and abs(dx)<=12 and 28<=y-360<=56:
            tol=max(tol,abs(dx),abs(dy))
        if k=='B' and v!=y and 31900<t<39000 and extra>=2 and abs(dx)<=10 and 18<=y-360<=44:
            tol=max(tol,abs(dx),abs(dy))
        if k=='B' and t>46500 and v!=y and extra>=2 and abs(dx)<=10 and 18<=y-360<=43:
            tol=max(abs(dx),abs(dy),tol)
        if abs(dx)>tol or abs(dy)>tol or edge_error(k,j,dx,dy):
            fine=(edge_error(k,j,dx,dy) and abs(dx)<9 and abs(dy)<9) or (k in ('R','S') and abs(dx)<8 and 8<=abs(dy)<=13)
            if fine:
                shift(p,c,dx if abs(dx)>3 else 0,dy if abs(dy)>3 else 0)
            else:
                zoom_tick(p,c,round(dx*1.35) if slow else dx,round(dy*1.32) if slow else dy)
            if k=='S' and j in TINY and (abs(dx)>45 or abs(dy)>25):sleep(.082)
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
        sleep(.223 if k=='B' and not slow else .254)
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
            last_choice=None
            if k=='B' and ordinary_points(r.score-h.score,h.multiplier):
                extra+=1
                extra_pos=x-z,y-w,t
            else:
                credited.append((x-z,y-w,k,t))
                if k=='B':
                    extra=0
                    extra_pos=None
                    if 47500<t<53700 and count<=9 and r.score>=500:
                        # Næste plads i første serie er i venstre kant.
                        home_z,home_w=(386,-62) if x-z<550 else (364,-54)
                        shift(p,c,max(-364,min(364,round((z-home_z)*.95))),min(95,max(-80,w-home_w)))
                        last_motion=last_shift=ms()
                if k=='R' and 21200<t<30700 and abs(x-z-594)<22 and y-w<340:
                    # Den store figur kommer i forreste række til højre.
                    zoom_tick(p,c,z+40,w+43)
                    last_motion=last_shift=ms()
        last_win=ms()
