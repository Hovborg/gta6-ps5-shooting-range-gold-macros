import math,sys
from session import *
from cops import chud
from hunt_int import BoardClock,FrozenBoard
clock=BoardClock()
def ref(s):
 return cv.imread(str(BASE/(s+'.png')),0)
def same(f,tag,box,t=.83):return similar(f.gray,box,ref(tag))>t
def label(f):
 return max(normscore(contrast(f.gray[476:505,1118-k:1220-k]),contrast(ref('192324_zombiePlay/a5')[476:505,1118:1220])) for k in (0,10))>.70 and normscore(contrast(f.gray[516:545,1118:1220]),contrast(ref('192324_zombiePlay/a5')[516:545,1118:1220]))>.78
def scoretitle(f):
 return same(f,'ziTimeout',(531,72,752,101),.91) and (same(f,'ziTimeout',(557,109,718,149),.88) or same(f,'zbGold',(547,109,732,149),.88))
def footer(f):return normscore(contrast(f.gray[643:669,1164:1259]),contrast(ref('zResult')[643:669,1164:1259]))>.7
def now(tag):
 c.guard()
 f=capture(p);h=chud(f.bgr)
 if h.time_ms and h.time_ms<60000:
  try:clock.fresh(h.time_ms,f.received)
  except FrozenBoard:
   c.frozen=True;raise
 if tag:
  c.pics[tag]=f
  c.events.append((tag,h.score,h.multiplier,h.time_ms,round(f.received-c.start)))
  if tag.startswith(('win','end','pause','view','a0','a10','a20','a30','a40','a50','a60')):print(tag,h.score,h.multiplier,h.time_ms,flush=True)
 return f,h
def start():
 f,h=now('before')
 def menu(g,n):
  return same(g,n,(1057,110,1257,138),.9) and same(g,n,(940,161,1255,204),.84)
 if menu(f,'ziPause'):
  p.tap('right',.08);sleep(.45);f,h=now('retry')
 if not menu(f,'ziRetry'):
  if not scoretitle(f):return False
  if not footer(f):
   p.tap('up',.065);sleep(.54);f,h=now('awake')
  if not scoretitle(f) or not footer(f):return False
 c.guard()
 p.tap('cross',.076)
 c.start=ms()
 sleep(3.43)
 prev=None;turned=False
 for i in range(160):
  f,h=now('count'+str(i) if i%35==0 else '')
  t=h.time_ms
  if i<5 and t==60000 and prev==t and not turned and label(f) and atroad(f):
   turned=True
   try:
    p.stick('right',.998,.006)
    sleep(1.148)
   finally:p.stick('right',0,0)
   sleep(.22);now('countTurn')
   continue
  if t and prev and 0<prev-t<300 and h.score==0 and t>52500 and label(f):
   c.pics['go']=f
   if not turned and atroad(f):
    try:
     p.stick('right',.998,.006)
     sleep(1.148)
    finally:p.stick('right',0,0)
    sleep(.33);now('rotated')
   p.press('l2')
   sleep(.5)
   f,h=now('view')
   return label(f)
  if t:prev=t
  sleep(.036)
 return False

def atroad(f):
 print("road",similar(f.gray,(34,38,1248,407),ref('zGame')))
 return same(f,'192802_zombiePlay/go',(160,43,992,580),.51) or any(same(f,n,(772,78,1003,538),.59) for n in ('191402_zombiePlay/go','191318_zombiePlay/go','zGame'))

from functools import lru_cache
ref=lru_cache(None)(ref)
tiles=[
 ('191439_zombiePlay/a3',621,310,16,19,32,'A'),
 ('191439_zombiePlay/a3',687,313,20,19,34,'B'),
 ('191439_zombiePlay/a19',445,316,18,18,22,'C'),
 ('zLate33',672,279,17,15,34,'C'),
 ('zLate33',716,275,14,17,28,'A'),
 ('zLate33',809,274,19,19,34,'D'),
 ('zPeek0',638,289,17,19,34,'E'),
 ('zFocus0',824,278,15,14,29,'E'),
 ('zFocus0',933,274,17,18,37,'A'),
 ('zFocus0',985,273,20,18,34,'B')]
@lru_cache(None)
def tile(i):
 n,x,y,w,t,b,k=tiles[i]
 a=ref(n)[y-t:y+b,x-w:x+w]
 c=ref(n)
 if x-w<=644 and x+w>=636 and y-t<=364 and y+b>=356:
  crop=c[350:371,630:651].copy()
  crop[7:14,7:14]=cv.GaussianBlur(crop,(13,13),4.5)[7:14,7:14]
  a=a.copy();x0=max(637,x-w);x1=min(644,x+w);y0=max(357,y-t);y1=min(364,y+b)
  if x0<x1 and y0<y1:a[y0-y+t:y1-y+t,x0-x+w:x1-x+w]=crop[y0-350:y1-350,x0-630:x1-630]
 return a,contrast(a)
from concurrent.futures import ThreadPoolExecutor
pool=ThreadPoolExecutor(6)
def icons(f,w=310,up=128,kinds='ABCDE',minimum=.51):
 g=f.gray
 x0=640-w;y0=360-up
 a=g[y0:360+up,x0:640+w];v=contrast(a)
 def part(n):
  res=[]
  for i in range(n,len(tiles),6):
   _,_,_,l,t,b,k=tiles[i]
   if k not in kinds or t+b>=up*2 or l>=w:continue
   ar,ed=tile(i)
   cc=cv.matchTemplate(v,ed,cv.TM_CCOEFF_NORMED)
   for count in range(3 if w>=64 else 1):
    q,(x,y)=cv.minMaxLoc(cc)[1::2]
    if q<minimum*.78:break
    u=normscore(a[y:y+t+b,x:x+2*l],ar)
    q=.65*q+.35*u
    if q>=minimum:
     res.append((round(q,3),x+x0+l,y+y0+t,k))
    cc[max(0,y-12):y+13,max(0,x-18):x+19]=-1.
  return res
 return sorted((u for vs in pool.map(part,range(6)) for u in vs),reverse=True)

tiles.extend([["191623_zombiePlay/a5",690,358,16,19,32,"D"],["191623_zombiePlay/one0",617,262,16,17,29,"B"],["191546_zombiePlay/a6",596,266,16,17,30,"C"],["191623_zombiePlay/one0",672,264,16,17,31,"D"]])

tiles.extend([["191658_zombiePlay/g9_1",630,360,14,16,34,"A"],["191658_zombiePlay/end",1017,348,17,17,32,"B"],["191658_zombiePlay/end",1161,348,18,18,34,"D"],["191658_zombiePlay/g4_1",643,360,17,17,31,"C"]])

tiles.extend([["191745_zombiePlay/a0",997,353,18,18,30,"C"],["191745_zombiePlay/a0",1093,350,18,19,32,"B"],["191745_zombiePlay/end",520,359,17,17,33,"B"],["191745_zombiePlay/end",678,358,16,16,30,"B"],["191745_zombiePlay/end",468,361,14,14,18,"E"]])

tiles.extend([["191855_zombiePlay/a24",727,455,21,19,15,"F"],["191855_zombiePlay/a28",742,456,18,18,14,"F"],["191855_zombiePlay/a35",661,365,14,14,25,"C"],["191855_zombiePlay/a35",706,370,15,14,24,"C"],["191855_zombiePlay/a37",578,367,16,16,28,"C"],["191855_zombiePlay/end",607,355,12,15,28,"A"],["191855_zombiePlay/a49",635,362,14,14,28,"D"],["191855_zombiePlay/a19",559,356,15,19,33,"A"],["191855_zombiePlay/a6",842,367,14,18,29,"A"]])

tiles.extend([["192324_zombiePlay/a5",814,354,15,16,30,"C"],["192324_zombiePlay/a23",580,367,16,17,28,"C"]])

tiles.extend([["192439_zombiePlay/a3",640,336,15,18,31,"D"],["192439_zombiePlay/a16",586,364,15,17,32,"D"],["192439_zombiePlay/a24",698,364,16,19,33,"D"],["192439_zombiePlay/a50",896,353,16,19,35,"A"],["192439_zombiePlay/a50",769,350,17,16,29,"B"],["192439_zombiePlay/a53",572,353,15,18,32,"B"]])

tiles.extend([["192554_zombiePlay/a19",641,360,15,16,24,"B"],["192554_zombiePlay/a39",646,358,16,16,25,"B"],["192554_zombiePlay/a60",657,358,13,13,22,"D"],["192554_zombiePlay/a60",705,358,13,14,24,"E"],["192554_zombiePlay/a67",540,360,14,14,24,"D"],["192554_zombiePlay/a67",586,357,14,14,24,"E"],["192554_zombiePlay/a67",641,424,17,17,16,"F"],["192554_zombiePlay/a70",614,425,18,16,15,"F"],["192554_zombiePlay/a97",503,355,12,12,25,"C"],["192554_zombiePlay/end",590,359,15,15,26,"D"],["192554_zombiePlay/end",627,356,15,15,27,"D"]])

tiles.extend([["193021_zombiePlay/a0",647,347,16,14,26,"B"],["193021_zombiePlay/a5",609,372,16,14,24,"D"],["193021_zombiePlay/a13",761,362,13,16,27,"A"],["193021_zombiePlay/a13",843,355,16,15,28,"A"],["193021_zombiePlay/a30",630,358,16,15,24,"C"],["193021_zombiePlay/a37",650,360,16,17,26,"A"],["193021_zombiePlay/a54",619,362,17,14,16,"F"],["193021_zombiePlay/a62",761,362,17,16,31,"E"],["193021_zombiePlay/a62",827,361,16,16,27,"E"]])

tiles.extend([["193209_zombiePlay/a35",528,363,16,16,28,"C"],["193209_zombiePlay/a35",664,365,16,16,24,"D"],["193209_zombiePlay/a45",605,375,16,18,28,"A"],["193209_zombiePlay/a45",532,383,15,14,24,"E"],["193209_zombiePlay/a60",667,361,12,12,21,"D"],["193209_zombiePlay/a60",711,359,13,16,25,"A"],["193209_zombiePlay/a67",674,303,16,14,25,"D"],["193209_zombiePlay/a83",586,350,13,14,24,"A"],["193209_zombiePlay/a94",639,362,13,12,23,"A"],["193209_zombiePlay/a94",674,365,12,12,21,"A"],["193209_zombiePlay/a94",579,367,12,13,23,"C"],["193209_zombiePlay/a100",701,367,12,11,23,"C"],["193209_zombiePlay/a103",629,356,12,12,24,"A"]])

tiles.extend([["193722_zombiePlay/a41",925,346,15,14,24,"C"],["193722_zombiePlay/a42",891,335,15,14,27,"C"],["193722_zombiePlay/a47",643,356,11,12,22,"B"],["193722_zombiePlay/a47",689,354,12,13,22,"B"],["193722_zombiePlay/a50",829,355,11,13,21,"B"],["193722_zombiePlay/a50",878,353,12,14,25,"B"],["193722_zombiePlay/a53",528,283,12,13,24,"B"],["193722_zombiePlay/a63",634,360,14,15,24,"A"],["193722_zombiePlay/a63",686,362,13,13,21,"C"],["193722_zombiePlay/a80",627,363,12,13,22,"D"],["193722_zombiePlay/a80",574,366,11,12,22,"B"],["193722_zombiePlay/a89",850,344,16,16,27,"A"],["193722_zombiePlay/a89",806,356,12,13,21,"B"]])

tiles.extend([["194239_zombiePlay/g41_0",633,360,13,12,23,"C"],["194239_zombiePlay/g41_0",679,357,13,14,24,"C"],["194239_zombiePlay/g42_0",643,361,12,13,24,"C"]])

tiles.extend([["194603_zombiePlay/a3",651,355,15,16,30,"B"],["194603_zombiePlay/a8",642,356,15,16,27,"B"],["194603_zombiePlay/a16",162,365,19,17,26,"D"],["194437_zombiePlay/a0",649,362,14,16,27,"D"],["194437_zombiePlay/a80",639,359,12,12,23,"D"]])

tiles.extend([["194647_zombiePlay/a22",526,379,12,16,24,"B"]])

tiles.extend([["194721_zombiePlay/a0",638,341,16,15,28,"D"],["194721_zombiePlay/a8",597,350,17,17,26,"D"]])

tiles.extend([["194807_zombiePlay/a5",652,358,16,16,27,"E"],["194807_zombiePlay/a0",636,347,15,16,26,"B"]])

tiles.extend([["194847_zombiePlay/a0",637,341,16,17,28,"D"],["194847_zombiePlay/a22",620,365,13,13,27,"C"],["194847_zombiePlay/a22",766,346,15,14,24,"B"],["194847_zombiePlay/a33",566,361,16,15,26,"B"],["194847_zombiePlay/a33",619,362,14,15,25,"C"],["194847_zombiePlay/a37",650,355,14,15,25,"B"],["194847_zombiePlay/a38",598,363,12,13,22,"A"],["194847_zombiePlay/a38",645,362,13,13,24,"A"],["194847_zombiePlay/a40",637,362,15,14,17,"F"],["194847_zombiePlay/a50",641,361,15,16,24,"A"],["194847_zombiePlay/a50",708,361,15,16,26,"D"],["194847_zombiePlay/a79",655,361,16,16,27,"A"]])

def lime(f,x,y):
 crop=f.bgr[y-9:y+10,x-9:x+10]
 h,s,v=cv.split(cv.cvtColor(crop,cv.COLOR_BGR2HSV))
 return np.count_nonzero((h>=22)&(h<56)&(s>=39)&(v>36))>=65 and np.count_nonzero((h>=24)&(h<56)&(s>=59)&(v>35))>=33
tiles[:]=[tile for i,tile in enumerate(tiles) if i not in (107,108)]

tiles.extend([["195212_zombiePlay/a19",708,352,16,16,27,"B"],["195212_zombiePlay/a19",624,355,16,16,27,"D"],["195212_zombiePlay/a12",611,372,16,16,27,"E"],["195212_zombiePlay/a41",522,356,16,16,27,"A"],["195212_zombiePlay/a51",578,362,14,14,23,"C"]])

tiles.extend([["195540_zombiePlay/a14",704,360,16,16,27,"D"],["195540_zombiePlay/a35",709,367,16,16,27,"B"]])

tiles.extend([["195711_zombiePlay/a38",634,365,16,16,26,"A"],["195711_zombiePlay/a35",701,345,16,0,45,"A"],["195711_zombiePlay/a91",861,327,16,16,27,"D"],["195711_zombiePlay/a67",623,361,12,15,27,"C"]])

@lru_cache(None)
def boardSign():
 forRef=[('194647_zombiePlay/a18',543,375),('192951_zombiePlay/a0',1244,140),('192951_zombiePlay/end',1163,151),('192439_zombiePlay/a3',561,346),('192910_zombiePlay/a1',1014,145),('192324_zombiePlay/a5',762,364)]
 return [contrast(ref(key)[y-13:y+34,x-22:x+22]) for key,x,y in forRef]
def sign(f):
 region=contrast(f.gray[46:579,105:1279])
 return max((round(q,3),x+127,y+59) for tpl in boardSign() for (q,(x,y)) in [cv.minMaxLoc(cv.matchTemplate(region,tpl,cv.TM_CCOEFF_NORMED))[1::2]])
def pad(dx,dy):
 adj=math.hypot(dx,dy*3.1)
 power=min(1.,.59+.41*(adj/75)**.59)
 if dx*dx+dy*dy<=1:return
 t=min(.775,.103+((adj/1390+.066) if adj>80 else .043+.073*(adj/80)**.93))
 print('pad',dx,dy,round(t,3),flush=True)
 c.guard()
 try:
  p.stick('right',power*dx/adj,power*dy*3.1/adj)
  sleep(t)
 finally:p.stick('right',0,0)
 sleep(.169)
def lock(tag,k,n=3):
 for i in range(n):
  f,h=now(tag+str(i))
  v=icons(f,140,80,k,.48)
  v=[u for u in v if lime(f,u[1],u[2])]
  if not v and i==0:v=[u for u in icons(f,418,108,k) if lime(f,u[1],u[2])]
  if v:v.sort(key=lambda i:(max(abs(i[1]-640),abs(i[2]-360))>8,math.hypot(i[1]-640,(i[2]-360)*1.75)-i[0]*72))
  if not label(f) or not v:return False
  if not h.time_ms or h.time_ms<700:continue
  q,x,y,t=v[0]
  if max(abs(x-640),abs(y-360))<=8 and q>=.49:
   sleep(.034)
   f2,h2=now(tag+'c'+str(i))
   v2=[v for v in icons(f2,34,49,t,.49) if abs(v[1]-x)<=6 and abs(v[2]-y)<=6]
   if not v2 or not label(f2) or not h2.time_ms or h.score is None or h2.score!=h.score or not 0<h.time_ms-h2.time_ms<388:continue
   q,x,y,t=v2[0]
   if max(abs(x-640),abs(y-360))>8 or not lime(f2,x,y):continue
   c.guard();p.tap('r2',.085);sleep(.369)
   f3,h3=now('win'+tag)
   c.last_kind=t
   return True
  if abs(x-640)+abs(y-360)>3:pad(x-640,y-360)
 return False
def play():
 for k in range(4):
  f,h=now('checkSign'+str(k))
  q,x,y=sign(f);print('sign',q,x,y)
  if q<.46 and k==0 and h.time_ms and label(f) and (same(f,'194647_zombiePlay/a0',(449,164,1011,465),.54) or same(f,'195827_zombiePlay/a0',(455,322,954,480),.62)):
   pad(-255,3);continue
  if q<.46 or not h.time_ms or not label(f):break
  if abs(x-566)<=42 and abs(y-367)<=20:break
  if abs(x-566)>295 and abs(y-367)>116:pad((x-566)*.86,(y-367)*.72)
  else:pad((x-566)*1.04,(y-367)*1.18)
 sleep(.35)
 hits=0;miss=0
 for j in range(250):
  f,h=now('a'+str(j))
  if j==33 and not hits:break
  if h.time_ms and ((h.time_ms<44400 and hits<4)):break
  if not label(f) or (h.time_ms and h.time_ms<880) or (h.score and h.score>=6000):break
  if h.time_ms and h.time_ms<31000 and h.score!=None and h.score<800:break
  if h.time_ms is None:continue
  prefs='ABCDE' if hits in (9,10) and h.time_ms>28200 else 'ABCDEF'
  if lock('g%d_'%j,prefs):
   hits+=1;miss=0;sleep(.126)
   if c.last_kind=='F' and hits>=10 and hits<14:pad(18,-58)
   if hits==1 and h.time_ms>53000:pad(-250,3)
   if hits==2 and h.time_ms>49300:pad(240,1)
   if hits==4 and h.time_ms>43800:pad(-24,0)
   if hits==6 and h.time_ms>37000:pad(-337,-2)
   if hits==8 and h.time_ms and h.time_ms>32000 and h.time_ms<40000:pad(276,-2)
   if hits==9 and h.time_ms>29500:pad(-88,0)
   if hits in (4,9,14,19,24) and h.time_ms>4500:
    p.tap('square',.095)
    if hits==19 and h.time_ms and h.time_ms<14000 and h.time_ms>5400:
     sleep(.6);pad(-210 if h.time_ms<9900 else 285,-2);sleep(1.75)
    elif hits==14:sleep(3.6)
    elif hits==9:sleep(3.93)
    else:sleep(2.1)
  else:
   miss+=1
   if miss==15 and hits!=3 and (hits not in (0,1,2,4,6,9) or not h.time_ms or h.time_ms<32900):pad(-187,0)
   elif miss==28 and hits not in (1,3):pad(-215 if hits==0 else (116 if hits in (2,4,6) else 232),0)
   elif miss==42:pad(-115,0);miss=0
   sleep(.045)

for i in range(len(tiles)):tile(i)
c=Session('zombiePlay')
with viewer() as p:
 if p.playing():raise RuntimeError('busy')
 try:
  if start():play()
 finally:
  p.release_all()
  sleep(.4)
  f,h=now('end')
  if not getattr(c,"frozen",False) and label(f) and h.time_ms and h.time_ms>900 and not (BASE/'STOP').exists():
   p.tap('options',.085);sleep(.84);now('pause')
  c.save()