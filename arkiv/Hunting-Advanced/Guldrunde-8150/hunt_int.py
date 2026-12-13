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
 ('054030_huntIntPlay/h105',674,371,17,47,5,6),
 ('054753_huntIntPlay/h87',694,331,41,108,21,14),
 ('054753_huntIntPlay/h51',644,334,17,15,23,8),
 ('054753_huntIntPlay/h51',688,360,16,45,7,6),
 ('054753_huntIntPlay/h163',658,342,22,22,42,10),
 ('054753_huntIntPlay/h303',671,391,23,64,10,9),
 ('054753_huntIntPlay/h219',491,318,15,15,23,7),
 ('054753_huntIntPlay/h139',814,322,24,22,42,10),
 ('054753_huntIntPlay/h0',635,297,22,22,42,10),
 ('054753_huntIntPlay/h139',675,380,25,68,12,10),
 ('054753_huntIntPlay/h11',698,375,18,46,8,7),
 ('055023_huntIntPlay/h7',677,367,24,21,48,11),
 ('055023_huntIntPlay/h147',648,351,18,14,33,8),
 ('055023_huntIntPlay/h147',875,354,18,16,30,8),
 ('055023_huntIntPlay/h215',694,405,23,49,12,10),
 ('055023_huntIntPlay/h227',620,354,26,22,44,11),
 ('055023_huntIntPlay/h287',759,366,17,45,7,7),
 ('055023_huntIntPlay/h323',824,338,38,100,23,14),
 ('055023_huntIntPlay/h255',674,379,17,42,7,7),
 ('055344_huntIntPlay/h64',656,351,36,101,17,14),
 ('055344_huntIntPlay/h67',817,330,37,97,16,14),
 ('055344_huntIntPlay/h143',540,302,17,16,36,8),
 ('055344_huntIntPlay/h199',714,374,19,53,11,10),
 ('055624_huntIntPlay/h119',628,351,18,16,30,8),
 ('055624_huntIntPlay/h167',685,385,20,45,11,10),
 ('055624_huntIntPlay/h77',543,398,21,65,13,9),
 ('055624_huntIntPlay/h215',581,362,14,39,4,6),
 ('055624_huntIntPlay/h219',658,361,15,39,4,6),
 ('055624_huntIntPlay/h219',752,335,15,14,26,7),
 ('055624_huntIntPlay/h203',650,345,18,16,31,9),
 ('055624_huntIntPlay/h77',686,346,26,22,44,10),
 ('055840_huntIntPlay/h119',642,346,19,17,30,9),
 ('055840_huntIntPlay/h103',676,314,19,16,30,9),
 ('055840_huntIntPlay/h83',642,356,23,22,39,11),
 ('055840_huntIntPlay/h156',690,376,25,20,47,11),
 ('055840_huntIntPlay/h68',524,402,17,61,8,10),
 ('060524_huntIntPlay/h84',775,374,24,17,41,11),
 ('060524_huntIntPlay/h94',721,366,18,46,6,8),
 ('060524_huntIntPlay/h143',694,373,23,29,14,9),
 ('060524_huntIntPlay/h94',640,355,24,22,44,11),
 ('060524_huntIntPlay/h2',615,372,16,43,8,7),
 ('060524_huntIntPlay/h175',665,378,13,39,5,6),
 ('061319_huntAdvPlay/h64',822,362,41,108,19,14),
 ('061319_huntAdvPlay/h68',806,345,40,107,20,14),
 ('062550_huntAdvPlay/h43',649,357,18,16,31,9),
 ('062550_huntAdvPlay/h106',623,336,16,14,24,7),
 ('062550_huntAdvPlay/h111',639,345,16,13,22,6),
 ('062550_huntAdvPlay/h115',630,355,16,14,26,6),
 ('062550_huntAdvPlay/h169',647,347,34,98,17,14),
 ('062550_huntAdvPlay/h177',645,342,32,97,-22,14),
 ('062550_huntAdvPlay/h188',660,351,16,14,23,6),
 ('062550_huntAdvPlay/h47',649,360,16,14,23,6),
 ('062110_huntAdvPlay/h72',626,354,19,16,24,7),
 ('062110_huntAdvPlay/h72',571,380,14,40,5,6),
 ('062110_huntAdvPlay/h72',719,359,20,17,31,8),
 ('062110_huntAdvPlay/h93',757,367,16,42,6,6),
 ('062110_huntAdvPlay/h105',650,350,17,15,28,8),
 ('062908_huntAdvPlay/h75',652,356,15,12,24,7),
 ('062908_huntAdvPlay/h79',660,355,15,14,24,7),
 ('062908_huntAdvPlay/h185',698,375,14,24,4,6),
 ('062908_huntAdvPlay/h191',616,360,16,15,21,6),
 ('063203_huntAdvPlay/h111',544,429,22,55,18,8),
 ('063818_huntAdvPlay/h135',688,392,25,70,20,9),
 ('063818_huntAdvPlay/h184',756,288,18,17,34,8),
 ('063818_huntAdvPlay/h80',669,356,18,17,31,8),
 ('063818_huntAdvPlay/h135',871,299,14,13,22,6),
 ('063818_huntAdvPlay/h8',854,375,18,47,8,7),
 ('062908_huntAdvPlay/h104',495,419,13,56,10,9),
 ('064609_huntAdvPlay/h60',657,352,34,105,6,12),
 ('064609_huntAdvPlay/h64',666,360,34,106,5,12),
 ('064609_huntAdvPlay/h72',622,343,34,104,5,12),
 ('064526_huntAdvPlay/h68',744,343,34,103,7,12),
 ('065309_huntAdvPlay/h59',721,363,18,14,30,8),
 ('065309_huntAdvPlay/h51',664,335,15,12,24,7),
 ('065309_huntAdvPlay/h51',633,340,17,14,27,8),
 ('065211_huntAdvPlay/h27',686,366,17,42,7,6),
 ('070249_huntAdvPlay/h98',625,424,24,61,17,9),
 ('070249_huntAdvPlay/h111',599,423,25,69,18,9),
 ('070249_huntAdvPlay/h131',524,383,15,38,7,6),
 ('070249_huntAdvPlay/h193',630,353,15,14,24,6),
 ('071837_huntAdvPlay/h19',665,371,22,21,34,10),
 ('071837_huntAdvPlay/h39',596,368,23,21,34,10),
 ('071905_huntAdvPlay/h23',661,370,23,20,34,10),
 ('072047_huntAdvPlay/h19',660,369,23,20,38,10),
 ('072047_huntAdvPlay/h27',641,360,22,22,34,10),
 ('072832_huntAdvPlay/h19',631,334,18,16,30,8),
 ('072832_huntAdvPlay/h71',645,359,18,16,30,8),
 ('072832_huntAdvPlay/h71',873,360,19,17,28,8),
 ('072832_huntAdvPlay/h83',635,359,18,16,30,8),
 ('072711_huntAdvPlay/h175',655,321,18,16,30,8),
 ('072711_huntAdvPlay/h187',725,327,18,16,31,8),
 ('072832_huntAdvPlay/h71',671,350,14,12,22,6),
 ('072832_huntAdvPlay/h83',619,352,15,12,22,6),
 ('072952_huntAdvPlay/h75',650,366,33,102,5,11),
 ('072952_huntAdvPlay/h83',608,334,30,95,6,11),
 ('073347_huntAdvPlay/h62',650,367,32,104,4,11),
 ('073347_huntAdvPlay/h67',615,349,32,104,4,11),
 ('073347_huntAdvPlay/h71',603,342,32,104,4,11),
 ('073347_huntAdvPlay/h75',707,341,32,104,4,11)]

@lru_cache(maxsize=1)
def daytime():
    a=art(pic('054753_huntIntPlay/h87'))
    b=art(pic('054753_huntIntPlay/h163'))
    c=art(pic('055344_huntIntPlay/h131'))
    d=art(pic('055840_huntIntPlay/h159'))
    return [(d[160:228,263:320],547,173),(d[217:278,481:575],765,230),(c[184:259,222:291],446,199),
            (a[183:246,576:646],423,173),(a[197:257,721:778],568,187),
            (b[186:256,305:366],576,186),(b[205:256,373:439],644,205)]

def board(g):
    r=stand(g)
    if max(r)[0]>.823:return r
    for template,l,t in daytime():
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[55:455,62:1155],template,cv.TM_CCOEFF_NORMED))
        r.append((round(v,3),x+62-l,y+55-t))
    return r if max(r)[0]>.822 and abs(max(r)[1])<431 and abs(max(r)[2])<158 else [(0.,0,0)]

@lru_cache(maxsize=1)
def sunny_refs():
    a=board_frame(art(pic('070249_huntAdvPlay/h131')),.78)
    b=board_frame(art(pic('070249_huntAdvPlay/h98')),.78)
    c=board_frame(art(pic('071557_huntAdvPlay/h119')),.78)
    d=board_frame(art(pic('071225_huntAdvPlay/h114')),.78)
    e=board_frame(art(pic('071905_huntAdvPlay/h71')),.78)
    noon=board_frame(art(pic('072406_huntAdvPlay/h15')),.78)
    side=board_frame(art(pic('072406_huntAdvPlay/h7')),.78)
    ff=board_frame(art(pic('074715_huntAdvPlay/h71')),.78)
    gg=board_frame(art(pic('074815_huntAdvPlay/h139')),.78)
    night=board_frame(art(pic('081424_huntAdvPlay/h189')),.78)
    return [(night[158:244,477:569],552,176),(ff[208:300,449:539],559,184),(gg[155:241,751:841],461,190),(noon[178:263,604:693],508,157),(side[202:285,494:568],574,181),(a[214:284,504:584],503,167),(b[207:272,705:786],467,185),(a[239:317,575:645],574,192),
            (c[152:227,782:863],440,183),(d[153:231,732:815],427,192),(e[200:276,415:496],531,154)]

def local_detail(g):
    d=edges(g)
    return d/np.sqrt(22+cv.blur(d*d,(11,11)))

@lru_cache(maxsize=1)
def log_patches():
    src=local_detail(board_frame(art(pic('070249_huntAdvPlay/h131')),.78))
    return [(src[y-29:y+29,x-33:x+33].copy(),x-34,y-76) for x,y in
            ((560,235),(626,257),(564,183),(466,286),(520,292))]

def matching_logs(g):
    # Three distinct areas must agree geometrically, even when the light changes.
    area=local_detail(g[53:392,118:1132])
    votes=[]
    for ref,l,t in log_patches():
        zone=area
        left=118
        top=53
        if votes:
            _,z,w=votes[0]
            x,y=z+l,w+t
            left=max(118,x-7)
            top=max(53,y-7)
            zone=area[top-53:y+ref.shape[0]+7-53,left-118:x+ref.shape[1]+7-118]
            if min(np.subtract(zone.shape,ref.shape))<0:continue
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(zone,ref,cv.TM_CCORR_NORMED))
        z=x+left-l
        w=y+top-t
        if v<.55 or abs(z)>410 or abs(w)>152:continue
        votes.append((v,z,w))
        agree=[p for p in votes if abs(p[1]-z)<=4 and abs(p[2]-w)<=4]
        if len(agree)>=3 and max(agree)[0]>=.655:
            return tuple(map(int,np.median([p[1:] for p in agree],axis=0)))
    return None

def sunny_board(g):
    for i,(ref,l,t) in enumerate(sunny_refs()):
        if i==0:
            locked=matching_logs(g)
            if locked is not None:
                # The flag represents a verified three-patch consensus.
                return [(1.,*locked)]
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g[60:390,130:1160],ref,cv.TM_CCOEFF_NORMED))
        if v>.898 and abs(x+130-l)<415 and abs(y+60-t)<159:
            return [(round(v,3),x+130-l,y+60-t)]
    return board(g)

def arcade(a):
    return read_hud(a).time_ms and max(board(art(a)))[0]>.81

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
    if a<9 and b<9:return shift(p,c,dx if a>4 else 0,dy if b>4 else 0)
    if b<7:dy=0
    if a<9:dx=0
    sx=np.sign(dx)
    sy=np.sign(dy)
    if b>a*.93 and b>=9:
        mag=.934
        x=float(np.clip(dx*.69/b,-.71,.71))
        y=sy*mag
        dt=min(.338,.144+.00254*b+(abs(x)*.027))
    elif a>70:
        x=.971*sx
        y=float(np.clip(dy*1.78/a,-.79,.79))
        dt=.123+.00114*a if a<147 else .186+.000699*a
    elif a>=26:
        x=.91*sx
        y=float(np.clip(.038*dy,-.83,.83))
        dt=.11+.00138*a
    else:
        x=(.735 if a<=15 else .78)*np.sign(dx)
        y=.62*np.sign(dy)
        if x and y:x*=.90
        dt=.108+.00135*max(a,b)
    c.guard()
    try:
        p.stick('right',float(x),float(y))
        sleep(dt)
    finally:p.stick('right',0,0)
    sleep(.153 if a<90 else .17)

@lru_cache(maxsize=144)
def icon(i):
    key,x,y,w,u,v,r=artwork[i]
    view=art(pic(('051759_huntIntPlay/' if '/' not in key else '')+key))
    if 'huntAdvPlay' in key:view=board_frame(view,.78)
    return view[y-u:y+v,x-w:x+w].copy()

def icons_in(g,slow=False):
    region=g[144:507,260:1060]
    results=[]
    for i,(_,_,_,w,u,v,_) in enumerate(artwork):
        if not slow and (19<=i<=23 or 30<=i<=32 or 87<=i<=90):continue
        if slow and i<19 and i not in (1,2,3,7,9,16):continue
        # The special G2 and bear templates require a registered Advanced scene.
        if i in (103,104,105,106,115,116,117,118,119,127,128,129,130,131,132):continue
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

@lru_cache(maxsize=144)
def coarse(i):
    a=icon(i)
    return cv.resize(a[:a.shape[0]//2*2,:a.shape[1]//2*2],None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)

def edges(a):
    x=a.astype(np.float32)
    return cv.subtract(x,cv.GaussianBlur(x,(11,11),2.7))

@lru_cache(maxsize=144)
def half(i):return edges(coarse(i))[1:-1,1:-1]

ADVANCED_VISUALS=frozenset((0,1,8,15,16,24,26,28,29,34,35,36,37,38,43,45,46,47,48,49,51,53,54,55,56,60,61,62,63,64,67,71,72,73,74,75,76,*range(77,133)))

def quick(g,slow=False,advanced=False):
    top=212 if advanced else 158
    region=g[top:480,342:1034]
    rough=cv.resize(region,None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)
    hits=[(0.,0,0,0)]
    contrast_g=edges(rough)
    for i,(_,_,_,w,u,v,_) in enumerate(artwork):
        if not slow and (19<=i<=23 or 30<=i<=32 or 87<=i<=90):continue
        if slow and i<19 and i not in (1,2,3,7,9,16):continue
        if i==41 or (advanced and i not in ADVANCED_VISUALS):continue
        if not advanced and i in (103,104,105,106,115,116,117,118,119,127,128,129,130,131,132):continue
        heat=cv.matchTemplate(contrast_g,half(i),cv.TM_CCOEFF_NORMED)
        for _ in range(4):
            _,score,_,(x,y)=cv.minMaxLoc(heat)
            if score<.535:break
            heat[max(0,y-9):y+10,max(0,x-12):x+13]=0
            x-=1
            y-=1
            l=max(0,x*2-4)
            t=max(0,y*2-4)
            part=region[t:y*2+u+v+5,l:x*2+w*2+5]
            _,q,_,(dx,dy)=cv.minMaxLoc(cv.matchTemplate(part,icon(i),cv.TM_CCOEFF_NORMED))
            if q>=.674 and score>=.678:
                q=max(q,min(.918,score*.57+q*.43+.09))
            hits.append((round(q,3),342+l+dx+w,top+t+dy+u,i))
    return hits

def board_frame(g,scale=1.0):
    if scale==1.0:return g
    if not .65<=scale<=1.3:raise ValueError(scale)
    m=cv.getRotationMatrix2D((640,360),0,scale)
    return cv.warpAffine(g,m,(1280,720),flags=cv.INTER_LINEAR)

@lru_cache(maxsize=1)
def overlay_refs():
    def get(n,x,y,l,t,r,b):
        g=board_frame(art(pic(n)),.78)
        return (g[y-t:y+b,x-l:x+r].copy(),l,t)
    return [
        get('073948_huntAdvPlay/h31',658,353,24,21,6,16),
        get('073948_huntAdvPlay/h27',645,353,24,21,6,16),
        get('073347_huntAdvPlay/h23',648,356,24,20,6,16),
        get('073823_huntAdvPlay/h27',658,363,24,20,6,16)],[
        get('074018_huntAdvPlay/h62',633,390,31,104,27,-47),
        get('080303_huntAdvPlay/h63',637,385,31,104,27,-47),
        get('080303_huntAdvPlay/h67',617,345,31,104,27,-47),
        get('080303_huntAdvPlay/h70',636,379,31,104,27,-47),
        get('073347_huntAdvPlay/h62',650,367,31,104,27,-47),
        get('072243_huntAdvPlay/h48',652,365,31,104,27,-47)]

def overlap_piece(g,z,w,seen,t):
    if seen==3 and 49300<t<56700:
        refs=overlay_refs()[0]
        x0,y0=z+580,w+344
        sx,sy=36,8
        delta=(21,11,45)
    elif 7<=seen<=11 and 37600<t<47300:
        refs=overlay_refs()[1]
        x0,y0=z+700,w+315
        sx,sy=15,11
        delta=(0,0,103)
    else:return []
    best=(0.,0,0,0)
    for ref,l,u in refs:
        left,top=x0-sx-l,y0-sy-u
        if left<344 or top<168:continue
        region=g[top:top+2*sy+ref.shape[0],left:left+2*sx+ref.shape[1]]
        if min(np.subtract(region.shape,ref.shape))<0:continue
        _,v,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(region,ref,cv.TM_CCOEFF_NORMED))
        if v>best[0]:best=(round(v,3),left+x+l+delta[0],top+y+u+delta[1],delta[2])
    return [best] if best[0]>=.814 else []

def cartoon_drift(last,kind,x,t):
    if last is None:return 0
    k,x0,t0=last
    dt=t0-t
    if k!=kind or not 105<=dt<=850:return 0
    rate=(x-x0)*1000/dt
    if 13<=abs(rate)<=49:return float(np.clip(rate,-33,33))
    return 0

def crossing_soon(dx,speed,dy):
    return abs(dy)<=6 and speed*dx<0 and abs(dx)<abs(speed)*.39

class FrozenBoard(RuntimeError):
    pass

class BoardClock:
    def __init__(self):
        self.last=None
        self.at=0
        self.stopped=False
    def fresh(self,remaining,now):
        if self.stopped or (self.last==remaining and now-self.at>=650):
            self.stopped=True
            raise FrozenBoard('Arcade timer stalled')
        if remaining==self.last:return False
        self.last=remaining
        self.at=now
        return True

def same_artwork(last,kind,x,t):
    if last is None:return False
    prev,u,start=last
    return kind==prev and 0<start-t<=875 and abs(x-u)<=5+(start-t)*.039

def moving_step(dx,vx):
    if vx*dx>0 and abs(dx)<18 and abs(vx)>21:
        return int(np.sign(dx))*max(27,abs(dx+round(vx*.43)))
    return dx+round(vx*.32)

def just_scored(last,kind,x,y,t):
    if last is None:return False
    prev,u,v,start=last
    return kind==prev and 0<=start-t<920 and abs(u-x)<20 and abs(v-y)<16

def duplicate(last,kind,x,y,t,seen):
    if not just_scored(last,kind,x,y,t):return False
    if seen==5 and kind==1 and 42000<t<51400:
        _,u,v,start=last
        if start-t>=350 and v-y>=8 and abs(x-u)>=5:return False
    return True

def enough_for_gold(score,mult,t,idx,x,y,quality):
    return bool(7875<=score<8000 and mult==5 and 470<=t<=2100 and quality>=.845 and
                idx in (29,61,62,76,88,90,94,113) and 650<=x<=673 and 368<=y<=378)

def focus_part(t,seen,score,z,spare,idx):
    if 43600<t<=51100 and seen in (4,5,6) and spare:return 3
    if 31800<t<42300 and 10<=seen<=12:return 5
    if 20100<t<=30700 and seen>=13 and (spare or t<28800 or seen>=15) and z<235 and idx not in (4,10,14,16,20,32,33,34,40,44,49,57,59,60,70,73,96,97,102,111,112):return 7
    if 1600<t<=10000 and score>=4000:return 11
    return 0

def waiting_position(seen,t,x,y):
    if seen==2 and 52500<t<58400:return 94,16
    if seen==4 and 43800<t<54700:return 97,49
    if seen==7 and 39100<t<49000:return -60,45
    if seen==10 and 33300<t<43800:return 83,31
    if seen in (14,15) and 25400<t<34400:return 238,3
    if seen in (16,17) and 26800<t<34400:return 270,-19
    return x,y

def across_seven(z,w,dx,dy,idx,t):
    if 21300<t<33100 and z>263 and w<7 and 195<dx<282 and -122<dy<-49 and idx in (1,8,28,37,48,56,63,64,67,80,81,82,85,86,87,89,91,92,93,95,98,99,100,107,108,109,114,120,121,122,123,124,125,126):
        return dx+68,dy-35
    return dx,dy

def prepared(seen,bonus,t,x,y):
    group_progress=seen-bonus
    if 35500<t<44400 and group_progress==10:return -106,44
    if 30800<t<38100 and group_progress==13:return 6,46
    if 25500<t<33900 and group_progress==15:return 293,-29
    return waiting_position(group_progress,t,x,y)

def extra_points(seen,t,partial,x,y):
    if 7<=seen<=9 and 40000<t<47500 and abs(x-700)<=14 and abs(y-315)<=13 and partial<2:
        return 0,27,9
    return 0,0,(7 if partial>=2 else 8)

def trailing(t,score,combo):
    if 49700<=t<51800 and score<200:return True
    if 40300<=t<42700 and score<600:return True
    if 31000<=t<37100 and (score<1130 or combo==1):return True
    if 19800<=t<25700 and (score<2040 or combo in (1,2)):return True
    return 650<t<18100 and score<2500

def busy_after_gap(before,current,elapsed):
    return elapsed<2600 and (current is None or current<=before)

def series(c,p,snap,seconds=60,win=5000):
    clock=BoardClock()
    scale=.78 if win==8000 else 1.
    start=ms()
    count=0
    seen=0
    pending=0
    noscore=0
    used_times=set()
    since_slow=-5000
    active_until=0
    last_refresh=-1
    last_change=0
    press_at=0
    refreshing=False
    wait_number=0
    wait_start=0
    recent_cartoon=None
    credited=None
    partial=0
    bonuses=0
    missing_since=None
    next_set=None
    previous=None
    wait_for_big=None
    last_win=start-600
    last_home=0
    last_seen=0
    absent=0
    for i in range(len(artwork)):icon(i)
    if win==8000:overlay_refs()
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
        try:
            if not clock.fresh(h.time_ms,f.received):
                sleep(.042)
                continue
        except FrozenBoard:
            c.frozen=True
            c.pics['stalled']=f
            c.events.append(('stalled',h.score,h.multiplier,h.time_ms))
            p.release_all()
            print('Timer stopped, controls released')
            return
        if h.time_ms<470:return
        if win==8000 and getattr(c,'ranked',False) and trailing(h.time_ms,h.score,h.multiplier):
            print('restart checkpoint',h.score,h.multiplier,h.time_ms)
            c.retry_ok=True
            return
        if 470<=h.time_ms<1450 and h.score<3500 and win==5000:return
        if 475<h.time_ms<1290 and h.score<3900 and win==5000:return
        if 470<=h.time_ms<1400 and win==8000 and h.score<2000:return
        if h.score>=win:
            sleep(h.time_ms/1000+.1)
            return
        pending=0
        g=board_frame(f.gray,scale)
        q,z,w=max(sunny_board(g) if win==8000 else board(g))
        if q<.823 and count==0:
            if absent<=3 and h.time_ms>58000:
                sleep(.068)
                continue
            print('Different start angle',q,z,w)
            return
        absent=absent+1 if q<.787 else 0
        if absent>7:return
        slow=bool(active_until) and (tinted(a) or ms()+3900<active_until)
        if not slow and 0<active_until<ms():active_until=0
        if slow and 0<active_until<ms():
            active_until=0
            slow_game(p,c)
            sleep(.47)
            continue
        number=_upper_right(a)
        if number==0:
            refreshing=True
        if number is not None and number>=5 and refreshing:
            refreshing=False
            press_at=ms()+430
        start_x,start_y=(126,46) if win==8000 else (206,13)
        if count==0 and h.time_ms>57000 and (abs(z-start_x)>22 or abs(w-start_y)>18):
            shift(p,c,max(-295,min(295,z-start_x)),max(-80,min(80,w-start_y)))
            count+=1
            continue
        options=getattr(c,'matcher',quick)(g,slow,win==8000)
        if win==8000 and q>=.823:options.extend(overlap_piece(g,z,w,seen,h.time_ms))
        if win==8000 and seen==7 and 39100<h.time_ms<47500 and wait_for_big is None and any(op[0]>=.81 and op[1]-z>560 for op in options):
            wait_for_big=h.time_ms
        def rank(t):
            v,x,y,j=t
            kind=1 if j in (0,1,5,8,11,17,19,22,23,25,26,27,28,30,37,39,41,42,43,46,47,48,50,56,58,63,64,65,66,67,68,69,71,74,79,80,81,82,85,86,87,89,91,92,93,95,98,99,100,107,108,109,114,115,116,117,118,119,120,121,122,123,124,125,126) else 2 if j in (3,7,24,36,52,54,55,77,78,83,84,103,104,105,106,127,128,129,130,131,132) else 3
            keep=.345 if kind==previous else 0
            if j in (0,5,17,19,22,23,25,26,27,30):keep+=.08
            if win==8000 and j in (4,10,14,16,20,32,33,34,40,44,49,57,59,60,70,73,96,97,102,111,112):keep+=.14
            if win==8000 and 43000<h.time_ms<52000 and kind==1 and 504<x-z<525 and seen==4:keep+=.62
            if win==8000 and j in (96,97,102,111,112) and 18500<h.time_ms<34000:keep+=.82
            if win==8000 and seen>=10 and same_artwork(recent_cartoon,kind,x-z,h.time_ms):keep+=.49
            if win==8000 and kind==1 and j in (1,37,48,56,67,79,98,99,107,109) and 1600<h.time_ms<=9400 and h.score>=4000:keep+=.22
            if kind==2:keep+=.82 if win==8000 else .14
            accepted=(v>=.81 or (win==8000 and v>=.793 and kind==previous and abs(x-640)<136 and abs(y-360)<66 and ms()-last_seen<1050) or (v>=.747 and kind==previous and abs(x-640)<48 and abs(y-360)<45 and ms()-last_seen<910))
            if win==8000 and duplicate(credited,kind,x-z,y-w,h.time_ms,seen):accepted=False
            if j in (115,116,117,118,119) and not (win==8000 and abs(x-z-546)<=19 and abs(y-w-346)<16):accepted=False
            if j in (103,104,105,106,127,128,129,130,131,132) and (win!=8000 or not (abs(x-z-700)<19 and abs(y-w-315)<18 and 34800<h.time_ms<47500 or abs(x-z-550)<20 and abs(y-w-316)<18 and h.time_ms<16500)):accepted=False
            if win==8000 and 31800<h.time_ms<43400:
                if seen-bonuses==10 and kind==1 and x-z>710:keep+=.73
                if seen-bonuses==11 and kind==1 and 554<x-z<696:keep+=.4
            if win==8000 and wait_for_big and seen==7 and h.time_ms>wait_for_big-430 and kind!=2:accepted=False
            if win==8000 and seen==5 and 43000<h.time_ms<50500 and x-z>710 and ms()-last_win<890:accepted=False
            if win==8000 and seen==4 and 43700<h.time_ms<53200 and x-z>708 and z>70:accepted=False
            if j==102 and (x>536 or abs(x-z-400)>16 or abs(y-w-401)>12):accepted=False
            return (accepted,v+keep-.0034*(abs(x-640)+abs(y-360)))
        options.sort(key=rank)
        value,x,y,idx=options[-1]
        tag='h'+str(count)
        c.events.append((tag,h.score,h.multiplier,h.time_ms,q,z,w,value,x,y,idx))
        count+=1
        if not rank(options[-1])[0] or abs(x-640)>381 or abs(y-360)>139 or q<.787:
            if missing_since is None:missing_since=ms()
            if count%4==0:c.pics[tag]=f
            if (not slow and q>.86 and ms()-last_win>(145 if win==8000 and 26000<h.time_ms<34600 and seen-bonuses>=15 else 415) and ms()-last_win<1440 and
                last_change and last_change!=last_refresh and (number in (1,2,3) or win==8000 and number in (4,5) and 26000<h.time_ms<33900) and not refreshing and
                ((h.time_ms>51500 and h.score>=225) or 43000<h.time_ms<50100 or
                 (34800<h.time_ms<38500 and number<=2) or (26700<h.time_ms<33800 and (win!=8000 or seen-bonuses>=13)) or
                 (15900<h.time_ms<24800 and number<=2)) and
                h.time_ms>3600 and max(sunny_board(g) if win==8000 else board(g))[0]>.823):
                c.guard()
                last_refresh=last_change
                print('gap',tag,number,h.time_ms)
                c.pics['gap'+str(seen)]=f
                p.tap('square',.094)
                if win==8000:
                    wait_number=number
                    wait_start=ms()
            if slow and ms()+840<active_until:active_until=ms()+840
            if next_set and next_set-h.time_ms<5450:home=214
            else:home=198 if h.time_ms>52000 else 61 if h.time_ms>42900 else 150 if h.time_ms>34000 else 133 if h.time_ms>11500 else 49
            if win==8000:
                home=102 if h.time_ms>50500 else 121 if h.time_ms>44500 else 58 if h.time_ms>38000 else 82
                if 18500<h.time_ms<31000 and 1900<=h.score<=3800 and 13<=seen-bonuses<=18:home=285
                if h.time_ms<8000:home=124
            home_y=15
            if win==8000:
                home,home_y=prepared(seen,bonuses,h.time_ms,home,home_y)
                if seen==7 and home==-60:home_y=70
                if seen==4 and home_y==49:home,home_y=123,51
            if not active_until and (win!=8000 or ms()-missing_since>(770 if previous else 328)) and q>=.823 and ms()-last_seen>355 and ms()-last_home>1490 and ms()-last_win>519 and (abs(z-home)>(25 if home_y!=15 else 67) or abs(w-home_y)>(16 if home_y!=15 else 39)):
                last_home=ms()
                c.pics[tag]=f
                if win==8000 and seen==4 and home_y==51 and abs(w-home_y)>12 and abs(z-home)<145:
                    zoom_tick(p,c,z-home,w-home_y)
                else:
                    shift(p,c,max(-298,min(298,z-home)),max(-74,min(74,w-home_y)))
            else:sleep(.058)
            continue
        c.pics[tag]=f
        last_seen=ms()
        missing_since=None
        previous=1 if idx in (0,1,5,8,11,17,19,22,23,25,26,27,28,30,37,39,41,42,43,46,47,48,50,56,58,63,64,65,66,67,68,69,71,74,79,80,81,82,85,86,87,89,91,92,93,95,98,99,100,107,108,109,114,115,116,117,118,119,120,121,122,123,124,125,126) else 2 if idx in (3,7,24,36,52,54,55,77,78,83,84,103,104,105,106,127,128,129,130,131,132) else 3
        window=4 if next_set and 2100<next_set-h.time_ms<7360 else 6 if 20350<h.time_ms<30200 else 7 if 12700<h.time_ms<20100 else 8 if 5800<h.time_ms<10800 else 0
        if win==8000:
            window=focus_part(h.time_ms,seen-bonuses,h.score,z,a[30,136,0]>194,idx)
            if window==11 and previous!=1 and h.time_ms>8700:window=0
            if window==5 and previous!=1 and seen-bonuses==10:window=0
            if ms()-last_win<400 or wait_number and ms()-wait_start<2630:window=0
        if window and window not in used_times and not refreshing and number and number>0 and not slow and not active_until and idx not in (3,7,24,36,52,54,55,77,78,83,84,103,104,105,106,127,128,129,130,131,132) and ms()-since_slow>3750 and a[30,99,0]>194:
            used_times.add(window)
            since_slow=ms()
            active_until=ms()+5400
            slow_game(p,c)
            sleep(.395)
            continue
        dx,dy=x-640,y-360
        tol=artwork[idx][-1]
        if idx in (2,6,9,12,13,15,18,21,29,31,35,38,45,51,53,61,62,72,75,76,88,90,94,101,110,113):
            dx-=18 if idx in (29,61,62,76,88,90,94,113) else 21
            dy-=11
            tol=8 if idx not in (29,61,62,76,88,90,94,113) else 7
        if win==8000 and previous==2:
            _,extra_y,tol=extra_points(seen,h.time_ms,partial,x-z,y-w)
            dy-=extra_y
            if extra_y:tol=12
        if win==8000 and 43400<h.time_ms<50500 and seen in (4,5) and previous==1 and idx in (87,100):dy-=4
        if win==8000 and idx in (98,99) and 37000<h.time_ms<45800 and seen>=7:tol=7
        if win==8000 and seen>=10 and previous==1 and idx in (98,99,107,108,109,114,115,116,117,118,119,120,121,122,123,124,125,126):tol=6
        if win==8000 and previous==3 and tol<=8:
            tol=6
        if win==8000 and idx in (29,61,62,76,88,90,94,113):
            dx+=1
            dy+=2
            tol=6
        if idx in (4,10,14,16,20,32,33,34,40,44,49,57,59,60,70,73,96,97,102,111,112):
            dx-=32
            dy-=17
            tol=11
        if win==8000 and 21000<h.time_ms<34000 and idx in (96,97,102,111,112):tol=10
        if win==8000 and idx in (80,81,82,85,86,87,92,93,95,100):tol=6
        if win==8000 and previous==1 and idx not in (0,5,17,19,22,23,25,26,27,30,39,42,43,46,50,65,68,69,71,74,79,80,81,82,85,86,87,89,91,92,93,95,98,99,100,107,108,109,114,115,116,117,118,119,120,121,122,123,124,125,126):
            tol=6
        vx=cartoon_drift(recent_cartoon,previous,x-z,h.time_ms) if win==8000 and not slow and previous!=2 and idx not in (96,97,102,111,112) else 0
        if win==8000 and previous==3 and slow:tol=4
        if win==8000 and idx in (29,61,62,76,88,90,94,113) and h.time_ms<33000:tol=5
        if win==8000 and seen==5 and 43000<h.time_ms<51200 and previous==1 and abs(x-z-514)<35:tol=8
        if win==8000 and seen==3 and previous==3 and 49300<h.time_ms<56500 and abs(x-z-599)<65:vx=28
        recent_cartoon=previous,x-z,h.time_ms
        dx+=round(vx*(.244 if previous==3 else .175))
        if win==8000 and previous==3 and not slow and vx and abs(dx)<=tol+2 and abs(dy)<=4 and 32000<h.time_ms<38900 and idx in (29,61,62,76,88,90,94,113):tol=8
        if win==8000 and count<=5 and h.score==0 and not slow and previous==1:tol=5
        if win==8000 and previous==1 and 5<abs(dy)<=7 and vx and abs(dx)<=tol+1:dy=int(np.sign(dy))*tol
        if win==8000 and previous==1 and h.score>=6700 and h.time_ms<4400:tol=8
        if win==8000 and enough_for_gold(h.score,h.multiplier,h.time_ms,idx,x,y,value):
            tol=max(abs(dx),abs(dy),tol)
        if win==8000 and 6600<h.time_ms<20500 and idx in (73,60,112,111,97,96):
            dx-=2
            dy+=2
            tol=8
        print(tag,idx,value,dx,dy,h.score,h.time_ms)
        if max(abs(dx),abs(dy))>tol and not (abs(dx)<=tol+1 and abs(dy)<=tol+1 and idx in (0,1,3,5,7,8,11,17,24,25,26,27,28,30,37,39,41,42,43,46,47,48,50,56,58,63,64,65,66,67,68,69,71,74,79,80,81,82,85,86,87,89,91,92,93,95,98,99,100,107,108,109,114,115,116,117,118,119,120,121,122,123,124,125,126)):
            if seen>=7 and crossing_soon(dx,vx,dy):
                sleep(.042)
                continue
            if vx and seen>=10:dx=moving_step(dx,vx)
            elif vx:dx+=round(vx*(.336 if previous==3 or seen>=7 else .264))
            if win==8000 and not slow:dx,dy=across_seven(z,w,dx,dy,idx,h.time_ms)
            if dx==0 and dy==0:continue
            zoom_tick(p,c,int(dx*1.35) if slow else dx,int(dy*1.32) if slow else dy)
            if win==8000 and not slow and (h.score==0 or 4<=seen<=6 or (7<=seen<=9 and 37000<h.time_ms<45800)):sleep(.055)
            if win==8000 and not slow and seen>=7 and abs(dy)>9 and abs(dx)<30:sleep(.037)
            if win==8000 and not slow and h.time_ms<33000 and abs(dx)>50:sleep(.041)
            continue
        if ms()-f.received>154 or q<.823:continue
        if win==8000 and ms()-last_win<221:
            sleep(.051)
            continue
        if win==8000 and wait_number and ms()-wait_start<2740:
            sleep(.054)
            continue
        if refreshing or ms()<press_at or (wait_number and busy_after_gap(wait_number,number,ms()-wait_start)):
            sleep(.075)
            continue
        c.guard()
        p.tap('r2',.063 if win==8000 else .08)
        if slow:
            sleep(.115)
            slow_game(p,c)
            active_until=0
        sleep(.256 if win==8000 and 7<=seen<=12 else .293 if win==8000 else .395)
        after,hh=snap('win'+str(seen))
        if win==8000 and previous==2 and hh.score and 0<hh.score-h.score<100*(h.multiplier or 1):
            partial+=1
            bonuses+=1
        if hh.score is not None and hh.score-h.score>=100*(h.multiplier or 1):
            if previous==2:partial=0
            credited=(previous,x-z,y-w,h.time_ms)
        previous=None
        recent_cartoon=None
        seen+=1
        if hh.score is None:
            sleep(.147)
            after,hh=snap("extra"+str(seen))
            if hh.score is None:return
        if hh.score<=h.score:
            if hh.multiplier and h.multiplier and hh.multiplier<h.multiplier and win==5000:return
            sleep(.126)
            again,k=snap('delay'+str(seen))
            if k.score is None:return
            noscore=(noscore+1) if k.score<=h.score else 0
            if noscore>=2:return
        else:noscore=0
        last_win=ms()
        if not noscore:last_change=last_win
        if _upper_right(after.bgr)==0:refreshing=True
        if win==5000 and idx in (3,7,24,36,52,54,55,77,78,83,84,103,104,105,106,127,128,129,130,131,132) and not noscore and h.time_ms>34000:next_set=h.time_ms
        if idx in (3,7,24,36,52,54,55,77,78,83,84,103,104,105,106,127,128,129,130,131,132) and not noscore and h.time_ms>34000 and hh.time_ms and hh.time_ms<h.time_ms and max(board(board_frame(after.gray,scale)))[0]>.823 and _upper_right(after.bgr) in (1,2,3,4):
            c.guard()
            last_refresh=last_change
            p.tap('square',.094)
            for tick in range(2):
                sleep(.326)
                probe,r=snap('interval'+str(tick))
                if r.time_ms is None and not c.s.hud(probe):return
