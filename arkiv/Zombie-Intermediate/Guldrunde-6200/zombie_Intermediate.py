import math,sys
from session import *
from cops import chud as base_hud,extra_red,read_hud,Hud
from arcade_score import _time_digits, _milliseconds
def red_digits(src):
 arr=src[641:657,1167:1255]
 b,g,r=arr.astype(np.int16).transpose(2,0,1)
 red=(r-g>52)&(r-b>42)
 if red.sum()<185:return None
 luma=cv.cvtColor(arr,cv.COLOR_BGR2GRAY)
 first=_time_digits(tuple((r>n)&red for n in (134,144,148,154,158)),1167)
 second=_time_digits(tuple((luma>n)&red for n in (64,68,72,76,80)),1167)
 if first is not None and second==first and first[:3]==[0,0,0] and first[3]<=5:
  return _milliseconds(first)
 return None
def chud(a):
 h=base_hud(a)
 if h.time_ms is not None:return h
 score=read_hud(a)
 if score.score is None or not score.multiplier:return h
 b=a.copy()
 b[580:630,1100:]=a[620:670,1100:]
 t=extra_red(b) or red_digits(a)
 return Hud(score.score,score.multiplier,t) if t is not None else h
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
    sleep(1.16)
   finally:p.stick('right',0,0)
   sleep(.22);now('countTurn')
   continue
  if t and prev and 0<prev-t<300 and h.score==0 and t>52500 and label(f):
   c.pics['go']=f
   if not turned and atroad(f):
    try:
     p.stick('right',.998,.006)
     sleep(1.16)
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
 board=ref("200759_zombiePlay/go")[232:295,779:851]
 for mult in [.92,1.,1.15,1.3]:
  q=cv.minMaxLoc(cv.matchTemplate(f.gray[60:499,50:1260],cv.resize(board,None,fx=mult,fy=mult),cv.TM_CCOEFF_NORMED))[1]
  if q>.79:
   print("road chart",q);return True
 if same(f,'200759_zombiePlay/go',(97,81,1206,502),.53):return True
 region=f.gray[258:690,268:1225]
 for nm in ['200726_zombiePlay/count0','200657_zombiePlay/count0']:
  a=ref(nm)
  if nm.startswith('200726'):x,y=785,451
  else:x,y=719,440
  p0=a[y-49:y+85,x-38:x+38]
  for s in [.94,1.,1.09]:
   v=cv.matchTemplate(region,cv.resize(p0,None,fx=s,fy=s),cv.TM_CCOEFF_NORMED)
   q,(xx,yy)=cv.minMaxLoc(v)[1::2]
   if q>.86:
    print('bin',q,xx+306,yy+307);return True
 print("road",similar(f.gray,(34,38,1248,407),ref('zGame')))
 return same(f,'200657_zombiePlay/go',(625,134,1110,574),.54) or same(f,'200657_zombiePlay/end',(650,110,1100,530),.59) or same(f,'192802_zombiePlay/go',(160,43,992,580),.51) or any(same(f,n,(772,78,1003,538),.59) for n in ('191402_zombiePlay/go','191318_zombiePlay/go','zGame'))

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
 if np.median(g[350:371,630:651])<61:
  g=g.copy()
  c0=g[349:372,629:652]
  c0[8:15,8:15]=np.median(c0)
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
 if np.median(v)<55 and np.count_nonzero(((h<12)|(h>168))&(s>39)&(v>14))>=150:return True
 if np.median(v)<89 and np.count_nonzero((h>=1)&(h<35)&(s>40)&(v>22))>=72:return True
 if np.median(v)<56 and np.count_nonzero((h>=22)&(h<85)&(s>29)&(v>15))>=69:return True
 if np.count_nonzero((h>=10)&(h<32)&(s>=88)&(v>22))>82 and np.median(s)>89:return True
 return np.count_nonzero((h>=22)&(h<56)&(s>=39)&(v>36))>=65 and np.count_nonzero((h>=24)&(h<56)&(s>=59)&(v>35))>=33
tiles[:]=[tile for i,tile in enumerate(tiles) if i not in (107,108)]

tiles.extend([["195212_zombiePlay/a19",708,352,16,16,27,"B"],["195212_zombiePlay/a19",624,355,16,16,27,"D"],["195212_zombiePlay/a12",611,372,16,16,27,"E"],["195212_zombiePlay/a41",522,356,16,16,27,"A"],["195212_zombiePlay/a51",578,362,14,14,23,"C"]])

tiles.extend([["195540_zombiePlay/a14",704,360,16,16,27,"D"],["195540_zombiePlay/a35",709,367,16,16,27,"B"]])

tiles.extend([["195711_zombiePlay/a38",634,365,16,16,26,"A"],["195711_zombiePlay/a35",701,345,16,0,45,"A"],["195711_zombiePlay/a91",861,327,16,16,27,"D"],["195711_zombiePlay/a67",623,361,12,15,27,"C"]])

tiles.extend([["200505_zombiePlay/a61",646,368,13,13,22,"B"],["200505_zombiePlay/a62",695,345,12,1,25,"B"],["200320_zombiePlay/a73",649,358,16,16,27,"B"],["200505_zombiePlay/a190",568,350,16,16,27,"D"],["200505_zombiePlay/a190",470,348,13,11,12,"A"]])

tiles.extend([["200823_zombiePlay/a15",744,156,15,16,27,"A"]])

tiles.extend([["200908_zombiePlay/a2",735,350,16,16,27,"B"]])

tiles.extend([["200947_zombiePlay/a59",592,351,13,13,23,"B"],["200947_zombiePlay/a59",639,349,12,13,23,"B"],["200947_zombiePlay/a71",605,345,15,15,25,"D"],["200947_zombiePlay/a80",575,346,15,15,25,"D"],["200947_zombiePlay/a80",509,345,12,14,22,"A"],["200947_zombiePlay/a91",640,364,14,15,27,"D"]])

tiles.extend([["201233_zombiePlay/a27",522,249,16,16,28,"E"],["201233_zombiePlay/a27",584,245,16,16,27,"B"],["201233_zombiePlay/a0",532,394,15,16,26,"C"]])

tiles[:]=[u for u in tiles if u[0:3]!=["200505_zombiePlay/a190",470,348]]

tiles.extend([["201328_zombiePlay/a61",585,362,13,13,23,"B"],["201328_zombiePlay/a61",629,359,12,12,25,"A"],["201328_zombiePlay/a137",551,360,14,14,24,"E"],["201328_zombiePlay/a137",593,356,13,14,20,"C"],["201328_zombiePlay/a137",633,357,12,12,22,"D"],["201328_zombiePlay/a142",639,360,15,14,27,"E"]])

tiles[:]=[u for i,u in enumerate(tiles) if i not in (130,139)]

tiles.extend([["201709_zombiePlay/a54",603,362,14,14,26,"C"],["201709_zombiePlay/a54",659,355,14,14,25,"D"],["201709_zombiePlay/a87",608,347,15,14,28,"D"],["201709_zombiePlay/a95",583,354,12,14,25,"D"],["201709_zombiePlay/a102",635,360,16,15,29,"D"],["201709_zombiePlay/a102",679,355,14,13,26,"C"]])

tiles.pop(141)

tiles.extend([["202320_zombiePlay/a54",646,361,13,13,26,"D"],["202320_zombiePlay/a54",693,361,14,13,25,"D"],["202320_zombiePlay/a110",624,355,13,13,25,"A"]])

tiles.extend([["202515_zombiePlay/a42",655,361,12,13,25,"D"],["202515_zombiePlay/a42",705,355,15,14,24,"D"],["202515_zombiePlay/a81",622,350,13,12,23,"D"]])

tiles.pop(149)

@lru_cache(None)
def boardSign():
 forRef=[("201233_zombiePlay/a27",481,244),("201150_zombiePlay/checkSign0",211,143),("200947_zombiePlay/a0",563,356),("200823_zombiePlay/a15",671,154),('194647_zombiePlay/a18',543,375),('192951_zombiePlay/a0',1244,140),('192951_zombiePlay/end',1163,151),('192439_zombiePlay/a3',561,346),('192910_zombiePlay/a1',1014,145),('192324_zombiePlay/a5',762,364)]
 return [contrast(ref(key)[y-13:y+34,x-22:x+22]) for key,x,y in forRef]
def sign(f):
 masked=f.gray[46:579,105:1279].copy()
 masked[310:319,531:540]=np.median(masked[307:322,528:543])
 region=contrast(masked)
 return max(((round(q,3),x+127,y+59) for tpl in boardSign() for (q,(x,y)) in [cv.minMaxLoc(cv.matchTemplate(region,tpl,cv.TM_CCOEFF_NORMED))[1::2]] if region[y:y+47,x:x+44].std()>.54),default=(0.,640,360))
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
  v=icons(f,140,80,k,.56 if h.time_ms and h.time_ms>33300 else .48)
  v=[u for u in v if lime(f,u[1],u[2])]
  if not v and i==0:v=[u for u in icons(f,373,108,k,.56) if lime(f,u[1],u[2])]
  if v:
   v=[u for u in v if not any(z[0]>u[0]+.095 and abs(z[1]-u[1])<17 and abs(z[2]-u[2])<19 for z in v)]
  if h.time_ms and h.time_ms>6100:
   v=[u for u in v if abs(u[2]-360)<46 or u[3]=='F' or u[0]>.64]
  if v:v.sort(key=lambda i:(max(abs(i[1]-640),abs(i[2]-360))>8,math.hypot(i[1]-640,(i[2]-360)*1.75)-i[0]*72))
  if not label(f) or not v:return False
  if not h.time_ms or h.time_ms<360:continue
  if h.time_ms and 7000<h.time_ms<13300 and h.score and h.score>=3200 and v:
   cluster=[u for u in v if u[0]>=.52 and any(16<abs(b[1]-u[1])<=44 and abs(b[2]-u[2])<16 and b[0]>=.52 for b in v)]
   if cluster and not any(abs(b[1]-640)<=8 and abs(b[2]-360)<=8 for b in v):
    v=sorted(cluster,key=lambda u:abs(u[1]-640)+abs(u[2]-360)-u[0]*22)
  q,x,y,t=v[0]
  if max(abs(x-640),abs(y-360))<=8 and q>=.49:
   sleep(.034)
   f2,h2=now(tag+'c'+str(i))
   v2=[v for v in icons(f2,34,49,t,.49) if abs(v[1]-x)<=6 and abs(v[2]-y)<=6 and max(abs(v[1]-640),abs(v[2]-360))<=8]
   if not v2 and i==1 and h2.time_ms and label(f2) and 0<h.time_ms-h2.time_ms<388:
    pad(x-640,y-360);continue
   if not v2 or not label(f2) or not h2.time_ms or h.score is None or h2.score!=h.score or not 0<h.time_ms-h2.time_ms<388:continue
   q,x,y,t=v2[0]
   if max(abs(x-640),abs(y-360))>8 or not lime(f2,x,y):continue
   if h2.score==700 and abs(x-640)>=7 and t=='B':
    pad(x-640,y-360);continue
   c.guard();p.tap('r2',.085);sleep(.335)
   f3,h3=now('win'+tag)
   if t=="F":c.after_f=0
   elif hasattr(c,"after_f"):c.after_f+=1
   c.last_kind=t
   return True
  if abs(x-640)+abs(y-360)>3:
   if x>841 and 7200<h.time_ms<13500:
    c.wentright=True;pad(x-640+43,y-360)
   else:pad(x-640,y-360)
 return False
def play():
 for k in range(4):
  f,h=now('checkSign'+str(k))
  q,x,y=sign(f);print('sign',q,x,y)
  if h.time_ms and label(f) and q<.46 and normscore(f.gray[110:538,50:1190],ref("202203_zombiePlay/a0")[110:538,50:1190])>.71:
   pad(406,-151);continue
  if h.time_ms and label(f) and normscore(f.gray[110:538,50:1190],ref("201940_zombiePlay/a0")[110:538,50:1190])>.64:
   pad(-560,-157);continue
  if k==0 and h.time_ms and label(f) and normscore(f.gray[110:538,50:1190],ref("201908_zombiePlay/a0")[110:538,50:1190])>.67:
   c.guard()
   try:
    p.stick('right',-1,.006)
    sleep(1.09)
   finally:p.stick('right',0,0)
   sleep(.25);continue
  if h.time_ms and label(f) and q<.46 and normscore(f.gray[135:523,202:1179],ref("201644_zombiePlay/a0")[135:523,202:1179])>.68:
   pad(603,0);continue
  if k==0 and h.time_ms and label(f) and max(similar(f.gray,(720,95,1190,520),ref(key)) for key in ('201527_zombiePlay/view','201527_zombiePlay/a0','201527_zombiePlay/end'))>.57:
   c.guard()
   try:
    p.stick('right',1,.006)
    sleep(1.052)
   finally:p.stick('right',0,0)
   sleep(.26);continue
  if k==0 and q<.46 and h.time_ms and label(f) and same(f,'201150_zombiePlay/a2',(193,108,1192,573),.59):
   pad(-530,86);continue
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
  if j==26 and not hits:break
  if h.time_ms and ((h.time_ms<44400 and (hits<4 or h.score is not None and h.score<400)) or (h.time_ms<50800 and hits==1)):break
  if not label(f) or (h.time_ms and h.time_ms<1880 and (h.score or 0)<5000) or (h.score and h.score>=6000):break
  if h.time_ms and h.time_ms<31100 and h.score!=None and h.score<1150:break
  if h.time_ms and h.time_ms<21000 and h.score is not None and h.score<2100:break
  if h.time_ms is None:continue
  prefs= 'ABCDE' if hits in (9,10) and h.time_ms>27500 else 'ABCDEF'
  if lock('g%d_'%j,prefs):
   hits+=1;miss=0;sleep(.245 if hits in (3,5,7,10,12,13,15,16,17,18) else .126)
   if c.last_kind=='F' and hits>=10 and hits<14:pad(27,-60)
   if hits==1 and h.time_ms>53000:pad(-250,3)
   if hits==2 and h.time_ms>49300:pad(240,1)
   if hits==4 and h.time_ms>43800:pad(-24,0)
   if hits==6 and h.time_ms>37000:pad(-337,-2)
   if hits==8 and h.time_ms and h.time_ms>32000 and h.time_ms<40000:pad(276,-2)
   if hits==9 and h.time_ms>29500:pad(-66,0)
   if hits in (12,13) and (getattr(c,'after_f',-1)==2 or hits==13 and h.time_ms<23500):hits=14
   if hits in (4,9,14,19,24) and h.time_ms>4500:
    p.tap('square',.095)
    if hits==19 and h.time_ms and h.time_ms<16300 and h.time_ms>4700:
     sleep(.6)
     if h.time_ms<9980 or getattr(c,'wentright',False):pad(-231,1)
     else:pad(285,-2)
     sleep(1.60)
    elif hits==14:sleep(3.6)
    elif hits==9:sleep(3.81)
    else:sleep(2.1)
  else:
   miss+=1
   if miss==15 and hits not in (3,9,10,11) and (hits not in (0,1,2,4,6,9) or not h.time_ms or h.time_ms<32900):pad(-187,0)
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