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
 prev=None
 for i in range(160):
  f,h=now('count'+str(i) if i%35==0 else '')
  t=h.time_ms
  if t and prev and 0<prev-t<300 and h.score==0 and t>52500 and label(f):
   c.pics['go']=f
   if atroad(f):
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
 return a,contrast(a)
def icons(f,w=310,up=128,kinds='ABCDE',minimum=.51):
 g=f.gray
 x0=640-w;y0=360-up
 a=g[y0:360+up,x0:640+w];v=contrast(a)
 res=[]
 for i,(_,_,_,l,t,b,k) in enumerate(tiles):
  if k not in kinds or t+b>=up*2 or l>=w:continue
  ar,ed=tile(i)
  cc=cv.matchTemplate(v,ed,cv.TM_CCOEFF_NORMED)
  q,loc=cv.minMaxLoc(cc)[1::2]
  if q<minimum*.78:continue
  x,y=loc
  u=normscore(a[y:y+t+b,x:x+2*l],ar)
  q=.65*q+.35*u
  if q>=minimum:
   res.append((round(q,3),x+x0+l,y+y0+t,k))
 return sorted(res,reverse=True)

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

@lru_cache(None)
def boardSign():
 forRef=[('192951_zombiePlay/a0',1244,140),('192951_zombiePlay/end',1163,151),('192439_zombiePlay/a3',561,346),('192910_zombiePlay/a1',1014,145),('192324_zombiePlay/a5',762,364)]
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
  v=icons(f,140,80,k)
  if not v and i==0:v=icons(f,418,108,k)
  if v:v.sort(key=lambda i:math.hypot(i[1]-640,(i[2]-360)*1.75)-i[0]*37);pass
  if not label(f) or not v:return False
  if not h.time_ms or h.time_ms<1200:continue
  q,x,y,t=v[0]
  if max(abs(x-640),abs(y-360))<=8 and q>.555:
   sleep(.028)
   f2,h2=now(tag+'c'+str(i))
   v2=[v for v in icons(f2,34,49,t,.55) if abs(v[1]-x)<=6 and abs(v[2]-y)<=6]
   if not v2 or not label(f2) or not h2.time_ms or h.score is None or h2.score!=h.score or not 0<h.time_ms-h2.time_ms<388:continue
   q,x,y,t=v2[0]
   if max(abs(x-640),abs(y-360))>8:continue
   c.guard();p.tap('r2',.085);sleep(.378)
   f3,h3=now('win'+tag)
   return True
  if abs(x-640)+abs(y-360)>3:pad(x-640,y-360)
 return False
def play():
 for k in range(4):
  f,h=now('checkSign'+str(k))
  q,x,y=sign(f);print('sign',q,x,y)
  if q<.46 or not h.time_ms or not label(f):break
  if abs(x-566)<=42 and abs(y-367)<=20:break
  if abs(x-566)>295 and abs(y-367)>116:pad((x-566)*.86,(y-367)*.72)
  else:pad((x-566)*1.04,(y-367)*1.18)
 sleep(.28)
 hits=0;miss=0
 for j in range(129):
  f,h=now('a'+str(j))
  if j==17 and not hits:break
  if not label(f) or (h.time_ms and h.time_ms<1720) or (h.score and h.score>=6000):break
  if lock('g%d_'%j,'ABCDEF'):
   hits+=1;miss=0;sleep(.203)
   if hits==1 and h.time_ms>54300:pad(-211,11)
   if hits==2 and h.time_ms>49300:pad(226,-8)
   if hits==4 and h.time_ms>43800:pad(-24,0)
   if hits==6 and h.time_ms>38000:pad(-363,-2)
   if hits==9 and h.time_ms>29500:pad(-80,0)
   if hits in (4,9,14,19,24):
    p.tap('square',.095);sleep(2.42)
  else:
   miss+=1
   if miss==7 and (hits not in (2,4,6,9) or not h.time_ms or h.time_ms<32900):pad(-187,0)
   elif miss==13:pad(116 if hits in (2,4,6) else 232,0)
   elif miss==21:pad(-115,0);miss=0
   sleep(.045)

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