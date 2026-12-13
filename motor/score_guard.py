"""Saloon Beginner scoreboard and read-only stage checks. No controller access."""
from frames import *
from functools import lru_cache

def _read(r,n):
    p=BASE/(r+'_round100')/(n+'.png')
    f=cv.imread(str(p))
    if f is None:raise ValueError(p)
    return f

def glyph(a,i):
    x=1237-17*i
    cell=a[598:628,x:x+17,:]
    # The white score stays neutral even over the warm, sunlit sand.
    low=np.min(cell,axis=2)
    return ((low>=171)&((cell.max(axis=2)-low)<=36)).astype(np.uint8)

def build():
    profiles=[[] for _ in range(10)]
    for (r,vals) in [('000905',[125,250,350,550,750,950,1150,1200,1500,1800,2100]),('235113',[125,250,350,550,750,950,1000,1050,1350,1650,1725,2025]),('001733',[125,None,225,225,225,250,350,350,375,375,400,400])]:
        for idx,v in enumerate(vals):
            if v is None:continue
            f=_read(r,str(idx*2)+'c')
            for pos,d in enumerate(reversed(str(v))):
                profiles[int(d)].append(glyph(f,pos))
    return np.stack([(np.mean(g,axis=0)>=.50).astype(np.uint8) for g in profiles])
DIGITS=build()

def read_score(a):
    number=0
    for i in range(4):
        g=glyph(a,i)
        if g.sum()<45:return number if i else None
        dist=np.count_nonzero(DIGITS^g,axis=(1,2))
        d=int(np.argmin(dist))
        top=np.partition(dist,1)
        if dist[d]>52 or int(top[1])-int(top[0])<8:return None
        number+=d*(10**i)
    return number

def gain(before,after):
    a=read_score(before)
    b=read_score(after)
    return None if a is None or b is None else b-a

def scene(f):
    g=cv.cvtColor(f[82:480,310:1050],cv.COLOR_BGR2GRAY)
    a=cv.resize(g,(370,199),interpolation=cv.INTER_AREA).astype(np.float32)
    edges=a-cv.GaussianBlur(a,(17,17),3.7)
    return np.clip(edges/(3+cv.GaussianBlur(np.abs(edges),(15,15),3.0)),-2,2)
def key(n):
    if n=='12p':return '12v3'
    if n=='14p':return '14v3'
    if n=='16p':return '16v3'
    if n=='22p':return '20p'
    return n

@lru_cache(maxsize=32)
def templates(n):
    ts=[]
    if n in ('0v1','0v6','2v1','2v6','4v3','6v3','8v3','10v3'):
        ts.append(scene(cv.imread(str(BASE/'030545_gold13'/(n+'.png'))))[12:-12,5:-5].copy())
    for r in ('000905','235757','233547','235113','001209','233247','232852','000222'):
        p=BASE/(r+'_round100')/(n+'.png')
        if not p.is_file():continue
        if n=='14v3' and r=='232852':continue
        if n=='18p' and r not in ('000905','235757','235113','001209','233247','232852','000222'):continue
        if n=='20p' and r not in ('000905','001209'):continue
        ts.append(scene(cv.imread(str(p)))[12:-12,5:-5].copy())
    if n=='20p':ts.append(scene(_read('001209','22p'))[12:-12,5:-5].copy())
    if n=='0v1':ts.append(scene(_read('002408',n))[12:-12,5:-5].copy())
    if n=='2v1':ts.append(scene(_read('022326',n))[12:-12,5:-5].copy())
    if n=='4v3':
        ts.append(scene(cv.imread(str(BASE/'024412_gold13/4v3.png')))[22:-22,5:-5].copy())
        for r in ('025730_gold13','025819_gold13'):
            ts.append(scene(cv.imread(str(BASE/r/'4v3.png')))[22:-22,6:-6].copy())
    if n in ('0v1','0v6','2v1','2v6'):
        for r in ('022541_gold13','023011_gold13','023104_gold13'):
            ts.append(scene(cv.imread(str(BASE/r/(n+'.png'))))[12:-12,5:-5].copy())
    if n in ('0v1','0v6'):
        ts.append(scene(_read('001733',n))[12:-12,5:-5].copy())
        ts.append(scene(cv.imread(str(BASE/'030249_gold13'/(n+'.png'))))[12:-12,5:-5].copy())
    return ts
def confidence(n,frame):
    g=scene(frame)
    return max((cv.minMaxLoc(cv.matchTemplate(g,r,cv.TM_CCOEFF_NORMED))[1] for r in templates(key(n))),default=-1)
MIN_SCENE=.65
def aligned(n,frame):
    return confidence(n,frame)>MIN_SCENE
