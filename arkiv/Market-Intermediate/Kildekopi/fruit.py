"""GTA VI, Rodgers Ranch, Market Intermediate fruit stand on PS5."""
from frames import *
from ui import similar,contrast,normscore
from functools import lru_cache
sys.path.insert(0,str(ROOT/'work/fruitclock'))
import market_clock as meter
sys.path.insert(0,str(ROOT/'work/ranch'))
import check_market_frames as sign

@lru_cache(maxsize=1)
def board():
    return sign.market_templates()

@lru_cache(maxsize=1)
def sunny_scenes():
    return tuple(meter._scene_features(cv.imread(str(BASE/(q+'.png')))) for q in (
        '033443_fruit/f4b','032817_fruitextra/row4','033117_fruitpart/far5x0',
        '031602_fruit/wait0','031752_fruit/f0c'))

def market_ms(a):
    hud,font,scenes=meter._references()
    value=meter._read_timer(a,hud,font)
    if value is None:return None
    if meter._is_market(a,sunny_scenes()) or sign.check(a,board())[1]:return value
    return value if meter._is_market(a,scenes) else None

def archive(key):
    a=cv.imread(str(ROOT/'work/ranch'/(key+'.png')))
    if a is None:raise FileNotFoundError(key)
    return a

@lru_cache(maxsize=1)
def waiting():
    return cv.imread(str(BASE/'marketNow3.png'),0),cv.cvtColor(archive('r4_0'),cv.COLOR_BGR2GRAY)

def menu(g):
    ref=waiting()[0]
    return similar(g,(984,517,1248,588),ref)>.89 and similar(g,(663,247,837,288),ref)>.88

def timeout(a):
    g=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
    return all(normscore(contrast(g[y:b,x:a]),contrast(waiting()[1][y:b,x:a]))>.78
               for x,y,a,b in ((534,68,749,98),(549,102,725,156),(568,157,712,189)))

def art(a):
    return cv.cvtColor(a,cv.COLOR_BGR2GRAY)

@lru_cache(maxsize=1)
def samples():
    entries=[]
    for label,q,x,y,w,h in (
        ('gulerod','r3_0',644,335,51,86),
        ('gulerod','r2d',635,338,53,85),
        ('appelsin','r8a_0',640,332,58,51),
        ('broccoli','r8b_4',641,335,55,80)):
        b=art(archive(q)[y-h//2:y+h//2,x-w//2:x+w//2])
        for scale in (.94,1.,1.09):
            entries.append((label,cv.resize(b,None,fx=scale,fy=scale)))
    bright=art(cv.imread(str(BASE/'031752_fruit/f0b.png')))
    for label,x,y in [('broccoli',576,272),('gulerod',713,272)]:
        b=bright[y-43:y+40,x-26:x+26]
        for scale in (.94,1.,1.09):
            entries.append((label,cv.resize(b,None,fx=scale,fy=scale)))
    front=art(cv.imread(str(BASE/'031836_fruit/f0c.png')))
    for label,x,y,height in [('gulerod',622,322,80),('appelsin',747,337,56)]:
        b=front[y-height//2:y+height//2,x-26:x+26]
        for scale in (.94,1.,1.09):
            entries.append((label,cv.resize(b,None,fx=scale,fy=scale)))
    last=art(cv.imread(str(BASE/'032429_fruit/f4c.png')))[305:390,607:660]
    for scale in (.94,1.,1.09):
        entries.append(('broccoli',cv.resize(last,None,fx=scale,fy=scale)))
    return entries

def sprites(a):
    ar=art(a[240:429,535:745])
    out=[]
    for label,pat in samples():
        _,value,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(ar,pat,cv.TM_CCOEFF_NORMED))
        out.append((round(value,3),label,535+x+pat.shape[1]//2,240+y+pat.shape[0]//2))
    return max(out)

def centered(a):
    value,label,x,y=sprites(a)
    if value>=.61 and abs(x-640)<=20 and -17<=360-y<=(32 if label=='appelsin' else 42):
        return label

@lru_cache(maxsize=1)
def icons():
    return art(archive('r3_0'))

def opening(a):
    # This additional gate only permits entering the in-game camera mode.
    g=art(a)
    if not all(normscore(contrast(g[y:b,x:a]),contrast(icons()[y:b,x:a]))>.74 for x,y,a,b in (
            (1163,664,1262,697),(1121,558,1214,585),(570,185,703,270))):return False
    return sign.check(a,board())[1] or meter._is_market(a,sunny_scenes())

def advances(f,t,g,u):
    if t is None or u is None or f.key==g.key or g.received<=f.received:return False
    drift=g.received-f.received-(u-t)
    if abs(drift)<155 and t<u:return True
    if abs(drift-500)>150:return False
    crop=(slice(561,585),slice(1230,1255))
    return normscore(f.gray[crop],g.gray[crop])<.9

@lru_cache(maxsize=1)
def small():
    row=art(cv.imread(str(BASE/'032817_fruitextra/row4.png')))
    wide=art(cv.imread(str(BASE/'032817_fruitextra/end.png')))
    dock=art(cv.imread(str(BASE/'fruitDock10.png')))
    last=art(cv.imread(str(BASE/'033325_fruit/far5x1.png')))
    artset=[
        (row,598,337,33,33),(row,532,333,28,47),
        (row,465,337,22,22),(dock,734,344,24,22),
        (wide,412,339,33,41),(wide,350,338,28,44),
        (wide,281,347,34,32),(last,647,369,32,32)]
    return [[cv.resize(im[y-h//2:y+h//2,x-w//2:x+w//2],None,fx=k,fy=k) for k in (.97,1.08,1.19)] for im,x,y,w,h in artset]

def badge(idx,a):
    ar=art(a[278:411,550:730])
    out=[]
    for i in ((0,),(1,),(2,3),(4,),(5,),(6,7))[idx]:
        for pat in small()[i]:
            _,value,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(ar,pat,cv.TM_CCOEFF_NORMED))
            out.append((round(value,3),550+x+pat.shape[1]//2,278+y+pat.shape[0]//2))
    return max(out)
