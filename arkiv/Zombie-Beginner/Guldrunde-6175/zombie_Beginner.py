import math,sys
from session import *
from cops import chud
def ref(s):
 return cv.imread(str(BASE/(s+'.png')),0)
def same(f,tag,box,t=.83):return similar(f.gray,box,ref(tag))>t
def label(f):
 return max(normscore(contrast(f.gray[516:545,1118-k:1220-k]),contrast(ref('zPeek0')[516:545,1118:1220])) for k in (0,10))>.74
def scoretitle(f):
 return same(f,'zResult',(559,72,722,100),.923) and (same(f,'zResult',(557,109,718,149),.88) or same(f,'cmGold',(555,108,730,149),.88))
def footer(f):return normscore(contrast(f.gray[643:669,1164:1259]),contrast(ref('zResult')[643:669,1164:1259]))>.7
def now(tag):
 c.guard()
 f=capture(p);h=chud(f.bgr)
 if tag:
  c.pics[tag]=f
  c.events.append((tag,h.score,h.multiplier,h.time_ms,round(f.received-c.start)))
  if tag.startswith(('win','end','pause','view','a0','a10','a20','a30','a40','a50','a60')):print(tag,h.score,h.multiplier,h.time_ms,flush=True)
 return f,h
def start():
 f,h=now('before')
 def menu(g,n):
  return same(g,n,(1057,110,1257,138),.9) and same(g,n,(940,161,1255,204),.84)
 if menu(f,'191318_zombiePlay/pause'):
  p.tap('right',.08);sleep(.45);f,h=now('retry')
 if not menu(f,'zRetry'):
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
     sleep(1.14)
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
 return any(same(f,n,(772,78,1003,538),.59) for n in ('191402_zombiePlay/go','191318_zombiePlay/go','zGame'))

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
def pad(dx,dy):
 adj=math.hypot(dx,dy*3.1)
 power=min(1.,.32+.68*(adj/86)**.46)
 t=min(.775,.103+((adj/1375+.046) if adj>80 else .103*(adj/80)**.4))
 print('pad',dx,dy,round(t,3),flush=True)
 c.guard()
 try:
  p.stick('right',power*dx/adj,power*dy*3.1/adj)
  sleep(t)
 finally:p.stick('right',0,0)
 sleep(.18)
def lock(tag,k,n=4):
 for i in range(n):
  f,h=now(tag+str(i))
  v=icons(f,534 if i==0 else 206,159,k)
  if v:v.sort(key=lambda i:math.hypot(i[1]-640,(i[2]-360)*1.75)-i[0]*37);pass
  if not label(f) or not v:return False
  if not h.time_ms or h.time_ms<1200:continue
  q,x,y,t=v[0]
  if max(abs(x-640),abs(y-360))<=7 and q>.565:
   sleep(.059)
   f2,h2=now(tag+'c'+str(i))
   v2=icons(f2,74,60,k,.56)
   if not v2 or not label(f2) or not h2.time_ms or h.score is None or h2.score!=h.score or not 0<h.time_ms-h2.time_ms<290:continue
   q,x,y,k=v2[0]
   if max(abs(x-640),abs(y-360))>7:continue
   c.guard();p.tap('r2',.114);sleep(.344)
   f3,h3=now('win'+tag)
   return True
  if abs(x-640)+abs(y-360)>3:pad(x-640,y-360)
 return False
def play():
 sleep(.54)
 hits=0;miss=0
 for j in range(129):
  f,h=now('a'+str(j))
  if not label(f) or (h.time_ms and h.time_ms<1260) or (h.score and h.score>=6000):break
  if lock('g%d_'%j,'ABCDEF'):
   hits+=1;miss=0;sleep(.14)
   if hits==2 and h.time_ms>53100:pad(-178,0)
   if hits==4 and h.time_ms>47300:pad(248,0)
   if hits in (9,18,27):p.tap('square',.095);sleep(1.43)
  else:
   miss+=1
   if miss==6:pad(-199,0)
   elif miss==14:pad(269,0)
   elif miss==22:pad(-210,0);miss=0
   sleep(.122)

c=Session('zombiePlay')
with viewer() as p:
 if p.playing():raise RuntimeError('busy')
 try:
  if start():play()
 finally:
  p.release_all()
  sleep(.4)
  f,h=now('end')
  if label(f) and h.time_ms and h.time_ms>900 and not (BASE/'STOP').exists():
   p.tap('options',.085);sleep(.84);now('pause')
  c.save()