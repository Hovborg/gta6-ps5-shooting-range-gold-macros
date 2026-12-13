"""Score route for the GTA VI Saloon Beginner minigame only."""
from frames import BASE,ROOT,cv,ms,wait_ms
from score_guard import read_score,gain,scene,MIN_SCENE
from functools import lru_cache

bonus_steps=(3,4,5,6,7,8,9)
@lru_cache(maxsize=1)
def plates_reference():
    return cv.imread(str(BASE/'022541_gold13/go.png'),0)

@lru_cache(maxsize=1)
def daylight():
    return cv.imread(str(BASE/'024804_gold13/go.png'),0)

@lru_cache(maxsize=1)
def evening():
    return cv.imread(str(BASE/'025046_gold13/go.png'),0)

@lru_cache(maxsize=1)
def sunny():
    return cv.imread(str(BASE/'030437_gold13/go.png'),0)

@lru_cache(maxsize=1)
def return_pose():
    return cv.imread(str(BASE/'023524_gold13/end.png'),0)

def displaced(g):
    from facade import locate_on_ranch
    r=return_pose()
    a,b,c=[locate_on_ranch(g,r,bb,35,65) for bb in [(360,212,443,275),(361,176,424,265),(699,219,791,287)]]
    if a[2]>.86 and b[2]>.79 and c[2]>.79 and max(abs(k[0]) for k in (a,b,c))<11 and abs(b[1]-c[1])<10:
        return (b[1]+c[1])/2-51

def plates(g):
    from facade import locate_on_ranch
    r=plates_reference()
    front=locate_on_ranch(g,r,(660,480,715,552),32,48)
    window=locate_on_ranch(g,r,(447,201,513,270),62,74)
    right=locate_on_ranch(g,r,(790,213,862,273),62,74)
    x,y,a=window
    u,v,b=right
    front2=locate_on_ranch(g,daylight(),(660,480,715,552),32,48)
    if front2[2]>front[2]:front=(front2[0],front2[1]-1,front2[2])
    front3=locate_on_ranch(g,evening(),(660,480,715,552),32,48)
    if front3[2]>front[2]:front=(front3[0]+1,front3[1]-1,front3[2])
    front4=locate_on_ranch(g,sunny(),(660,480,715,552),32,48)
    if front4[2]>front[2]:front=(front4[0],front4[1]-2,front4[2])
    if (front[2]>.93 and a>.73 and b>.61 and abs(x-u)<=5 and abs(y-v)<=7
            and abs(front[0]-.34*x)<6 and abs(front[1]-.51*y)<6):
        return x,y

def prepare(c,f,d):
    import time,math
    from preflight import setup_view,salon_home,four
    if not d['scene'] or d['go'] or d['count']!=0 or c.adjusts>=3:return False
    offs=plates(f.gray)
    if offs:
        x,y=offs
        if abs(x)<=5 and abs(y)<=3:return True
        if abs(x)<7:x=0
        if abs(y)<5:y=0
        mag=math.hypot(x,y)
        if mag==0:return True
        length=min(.64,.42+mag*.005)
        cmd=(length*x/mag,length*y/mag,min(.257,.113+.0021*mag))
    else:
        a,b,_,_=salon_home(f.gray)
        plate=four(f.gray)[0]
        alt=displaced(f.gray)
        if alt is not None:
            cmd=(-.85,max(-.34,min(.34,alt*.008)),.263)
        elif abs(b[0]+190)>14 or b[2]<.68 or abs(b[1])>70 or not (-135<plate[0]<-95 and plate[2]>.9):
            return setup_view(c,f,d)
        else:cmd=(-.85,max(-.34,min(.34,b[1]*.008)),.263)
    d['pose13']=offs
    print('Plads 4',offs,cmd,flush=True)
    c.pics['cal'+str(c.adjusts)]=f
    c.guard()
    c.adjusts+=1
    try:
        c.p.stick('right',cmd[0],cmd[1])
        time.sleep(cmd[2])
    finally:c.p.stick('right',0,0)
    time.sleep(.29)
    return False

def recorded_pose(g):
    from facade import locate_on_ranch,bench_pair
    q=plates(g)
    if q and max(map(abs,q))<=4:
        for ref in (plates_reference(),daylight(),evening(),sunny()):
            signs=[locate_on_ranch(g,ref,b,8,8) for b in [(660,480,715,552),(363,474,420,551)]]
            if all(z>.86 and abs(x)<=4 and abs(y)<=3 for x,y,z in signs):return True
    if q and abs(q[0])<=5 and abs(q[1])<=4 and all(b[2]>.95 and max(map(abs,b[:2]))<=5 for b in bench_pair(g)):
        return True
    r=cv.imread(str(BASE/'000905_round100/go.png'),0)
    a,b=[locate_on_ranch(g,r,box,8,8) for box in [(665,488,701,530),(368,485,404,534)]]
    home=locate_on_ranch(g,r,(445,206,513,270),12,12)
    return (a[2]>.80 and b[2]>.96 and abs(a[0])<=4 and abs(a[1])<=3
            and max(map(abs,b[:2]))<=5 and home[2]>.8 and max(map(abs,home[:2]))<=8)
def calendar(offsets):
    return (offsets[:2]+[11850,16380,23100,28150,34000,37400,42400]+offsets[9:])[:len(offsets)]

@lru_cache(maxsize=1)
def cycle_icons():
    return [cv.imread(str(BASE/'023820_gold13'/(q+'.png')),0)[16:38,1219:1237] for q in ('6bonusPts','6c')]
def intermission(a):
    from ui import normscore
    g=cv.cvtColor(a[16:38,1219:1237],cv.COLOR_BGR2GRAY)
    zero,full=cycle_icons()
    return normscore(g,zero)>.972 and normscore(g,zero)>normscore(g,full)

def fast_third(c,begin,ps,shot,before,initial):
    from rounds import num
    from score_guard import confidence
    wait_ms(begin+1030)
    f=shot('4bonusPts')
    if c.events[-1]['panel'] and gain(before,f)==0:
        wait_ms(begin+1145)
        f=shot('4bonusCheck')
    d=c.events[-1]
    d.update(actual_score=read_score(f))
    if not d['panel'] or d['same_pixels']:return 'scene'
    if num(f)==initial+1 and gain(before,f)==100:return 'Bullseye'
    if num(f)!=initial or gain(before,f)!=25:return 'mangler bonus'
    c.guard()
    tick=ms()
    try:
        ps.stick('right',.242,-.97)
        wait_ms(tick+425)
    finally:ps.stick('right',0,0)
    wait_ms(tick+519)
    v=shot('4v3')
    d=c.events[-1]
    sim=confidence('4v3',v)
    d.update(stage_similarity=round(sim,4),actual_score=read_score(v))
    if not d['panel'] or d['same_pixels'] or num(v)!=initial or gain(f,v)!=0 or sim<=MIN_SCENE:return 'afvigelse'
    if wait_ms(tick+603)>65:return 'late'
    c.guard()
    ps.tap('r2',.081)
    wait_ms(tick+1120)
    after=shot('4c')
    if not c.events[-1]['panel']:return 'scene'
    if num(after)==initial+1 and gain(f,after) in (100,200):return 'Bullseye'
    return 'point' if gain(f,after) in (25,50) else 'fejl'

@lru_cache(maxsize=12)
def ranch_views(n):
    tag=str((n-1)*2)+'b.png'
    names=[ROOT/'work/ranch'/(p+tag) for p in ['vq','vo','vl','ty','vd']]
    names.extend(BASE/p/tag for p in ['230859_locked100','230715_locked100','230454_play100'])
    if n==3:names.extend([BASE/'022541_gold13/4bonus.png',BASE/'224522_saved100/4bonus.png'])
    if n==4:names.append(BASE/'023416_gold13/6bonus.png')
    if n==5:names.append(BASE/'024945_gold13/8bonus.png')
    if n in (5,6,7):names.append(BASE/'025516_gold13'/(str((n-1)*2)+'bonus.png'))
    return [scene(cv.imread(str(p)))[14:-14,8:-8].copy() for p in names if p.exists()]

def match_view(n,a):
    g=scene(a)
    best=max(cv.minMaxLoc(cv.matchTemplate(g,r,cv.TM_CCOEFF_NORMED))[1] for r in ranch_views(n))
    if best<=MIN_SCENE and n in (4,5,6,7,9):
        from score_guard import templates
        # Compare the same Saloon facade just before the saved camera motion.
        for r in templates(str(2*n-2)+'v3'):
            _,c,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(g,r[21:-21,:],cv.TM_CCOEFF_NORMED))
            if 4<=y<=28 and abs(x-5)<=4:best=max(best,c)
    return best

def second_offset(a):
    from facade import locate_on_ranch,gray
    r=cv.imread(str(BASE/'000905_round100/2v1.png'),0)
    g=gray(a)
    coords=[locate_on_ranch(g,r,bb,10,66) for bb in [(525,174,584,247),(710,228,785,305)]]
    if not all(z>.67 and abs(x)<5 for x,y,z in coords):return 0
    if all(-57<=y<=-41 for x,y,z in coords):return .311
    if all(-40<=y<=-30 for x,y,z in coords):return .267
    return 0

def advance(c,n,t,before,begin,ps,shot):
    from rounds import num
    c.guard()
    initial=num(before)
    if initial<0 or read_score(before) is None:return 'bonus ukendt'
    wait_ms(begin+120)
    ps.press('l2')
    try:
        wait_ms(begin+644)
        candidate=shot(t+'bonus')
        f=c.events[-1]
        quality=match_view(n,candidate)
        f.update(bonus_match=round(quality,4),actual_score=read_score(candidate))
        if not f['panel'] or f['same_pixels'] or num(candidate)!=initial or gain(before,candidate)!=0 or quality<=MIN_SCENE:return 'bonus ukendt'
        if wait_ms(begin+730)>75:return 'late'
        c.guard()
        ps.tap('r2',.081)
        if n==3:return fast_third(c,begin,ps,shot,before,initial)
        wait_ms(begin+938)
    finally:ps.release('l2')
    wait_ms(begin+1300)
    result=shot(t+'bonusPts')
    state=c.events[-1]
    state.update(actual_score=read_score(result))
    if not state['panel'] or state['same_pixels']:return 'scene'
    delta=gain(before,result)
    if num(result)==initial+1 and delta in (100,200,300,400,500):return 'Bullseye'
    if delta not in (25,50,75,100,125) or num(result)!=initial:return 'mangler bonus'
    if intermission(result):
        for i in range(10):
            wait_ms(begin+2840+i*82)
            again=shot(t+'cycle'+str(i))
            if not c.events[-1]['panel'] or gain(result,again)!=0:return 'scene'
            if not intermission(again) and not c.events[-1]['same_pixels']:break
        else:return 'scene'
    return 'ready'

def play(steps):
    from session import Session
    from rounds import run_saved,templates
    assert 1<=steps<=12
    for tag in ('0v1','0v6','2v1','2v6','4v3','6v3','8v3','10v3','12v3','14v3','16v3','18p','20p','22b'):
        assert templates(tag)
    for n in bonus_steps:assert ranch_views(n)
    c=Session('gold13')
    c.prepare_view=prepare
    c.run(lambda state:run_saved(state,100,steps,saloon_bonus=True))
    print(getattr(c,'res',[]))

if __name__=='__main__':
    import sys
    import gold
    gold.play(int(sys.argv[1]))
