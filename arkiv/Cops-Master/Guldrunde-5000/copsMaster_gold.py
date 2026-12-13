from session import *
from advanced import pic
sys.path.insert(0,str(ROOT/'work/arcade_score'))
from arcade_score import read_hud
from hunt_int import *
for i in range(len(artwork)):icon(i);half(i)
daytime()
from cops import chud as board
def move(x,y,d):
 c.guard()
 for _ in range(7):
  h=board(capture(p).bgr)
  if h.time_ms:break
  sleep(.036)
 if not h.time_ms or h.time_ms < 600+d*1000:raise ValueError(h)
 try:
  p.stick('right',x,y)
  sleep(d)
 finally:p.stick('right',0,0)
 sleep(.269)
c=Session('copsMasterPlay')
ref=pic('copsMasterRetry')
pause=pic('copsMasterPause')
from advanced import art
def menu(f,sel=False):
 ref2=art(ref if sel else pause)
 return similar(f.gray,(936,155,1260,221),ref2)>.88 and normscore(contrast(f.gray[110:142,1010:1256]),contrast(ref2[110:142,1010:1256]))>.88
def snap(name):
 c.guard()
 f=capture(p)
 c.pics[name]=f
 h=board(f.bgr)
 c.events.append((name,h.score,h.multiplier,h.time_ms,round(f.received-c.start)))
 print(name,h.score,h.multiplier,h.time_ms,flush=True)
 return f,h
retry=True
with viewer() as p:
 if p.playing():raise RuntimeError('busy')
 f,_=snap('before')
 if retry and menu(f):
  p.tap('right',.08)
  sleep(.44)
  f=capture(p)
 if not menu(f,retry):
  mat=art(pic('copsSilverResult' if 'copsMaster'=='cops' else '104658_copsIntPlay/end' if 'copsMaster'=='copsInt' else 'copsMasterResultOne'))
  def title(f):return similar(f.gray,(549,72,728,100),mat)>.927 and normscore(contrast(f.gray[102:151,545:735]),contrast(mat[102:151,545:735]))>.85
  def foot(f):return normscore(contrast(f.gray[642:668,1164:1258]),contrast(mat[642:668,1164:1258]))>.68
  if 'copsMaster'=='copsMaster' and not title(f):mat=art(pic('cm2400'))
  if not retry or not title(f):raise RuntimeError('menu')
  if not foot(f):
   p.tap('up',.066)
   sleep(.54)
   f=capture(p)
  if not title(f) or not foot(f):raise RuntimeError('footer')
 try:
  c.guard()
  p.tap('cross' if retry else 'options',.08)
  c.start=ms()
  sleep(3.21 if retry else .89)
  last=None
  for i in range(250 if retry else 17):
   c.guard()
   f=capture(p)
   h=board(f.bgr)
   if i%29==0:c.pics['wait'+str(i)]=f
   t=h.time_ms
   if t and last and 0<last-t<300 and h.score is not None and (not retry or h.score==0):
    c.pics['go']=f
    p.press('l2')
    sleep(.537)
    f,h=snap('view')
    from cops import *
    def detail(tag,i=0):
     f,h=snap(tag)
     v=piece(f.gray,i)
     if i == 120:v=(v[0],v[1]-4,v[2])
     print(tag,'slot',i,v,allowed(f.bgr),flush=True)
     return f,h,v
    def select_icon(i,window=10):
     f,h,(q,x,y)=detail('check'+str(i),i)
     if not allowed(f.bgr) or not h.time_ms or h.time_ms<800 or q<.57 or abs(x-640)>window or abs(y-360)>window:return False
     sleep(.018 if i in (146,147,148) else .065)
     f2,h2,(q2,x2,y2)=detail('second'+str(i),i)
     if i in (146,147,148):
      for j in range(7):
       if h2.time_ms and h2.time_ms<h.time_ms:break
       if f2.received-f.received>=275:break
       sleep(.014)
       f2,h2,(q2,x2,y2)=detail('second'+str(i),i)
     if not allowed(f2.bgr) or not h2.time_ms or h2.score!=h.score or not 0<h.time_ms-h2.time_ms<330 or q2<.57 or abs(x2-640)>window or abs(y2-360)>window:return False
     if i==5 and abs(x2-x)>2:return False
     c.guard()
     p.tap('r2',.075)
     sleep(.393)
     f,h=snap('win'+str(i))
     c.pics['points'+str(h.score)]=f
     return True
    def slide(dx,dy):
     adj=math.hypot(dx,dy*2.35)
     power=min(1.,.32+.68*(adj/86)**.46)
     t=min(.775,.103+(adj/882 if adj>80 else .08*(adj/80)**.52))
     print('pad',round(power,2),round(t,3),flush=True)
     move(power*dx/adj,power*dy*2.35/adj,t)
    def turn(i,window=10):
     for j in range(7):
      f,h,(q,x,y)=detail('u%d_%d'%(i,j),i)
      if q<.505 or (i>=18 and (abs(x-640)>(126 if j>0 else 222) or abs(y-360)>109)) or not allowed(f.bgr):return False
      if abs(x-640)<=window and abs(y-360)<=window:
       if select_icon(i,window):return True
       if q<.57:return False
      else:slide(x-640,y-360)
     return False
    clock=BoardClock()
    def screen(k):
     f=capture(p);c.guard()
     h=chud(f.bgr)
     t=h.time_ms
     if t is not None:
      try:clock.fresh(t,f.received)
      except FrozenBoard:
       c.frozen=True
       p.release_all()
       raise
     return f,h,t
    def wait_for(idx,no,too_late,window):
     startx=ms()
     while ms()-startx<(9850 if idx==120 else 7500):
      f,h,t=screen(idx)
      if t is not None:
       if t<too_late:return
       if idx==109 and t>max(80550,next((v[3] for v in c.events if v[0]=="win108" and v[3]),87000)-6080):
        sleep(.045);continue
       q,x,y=piece(f.gray,idx)
       if q>({109:.68,110:.68,116:.635,118:.71,120:.731,139:.69,141:.773,121:.599}.get(idx,.565)) and abs(x-640)<(132 if no>0 else 248) and abs(y-360)<100 and allowed(f.bgr):
        sleep(.044)
        if turn(idx,window):return True
      if int((ms()-startx)/160)%5==0:c.pics["waitSlot%d_%d"%(no,int((ms()-startx)/1000))]=f
      sleep(.068)
    
    base_detail=detail
    def detail(tag,i=0):
     f,h,(q,x,y)=base_detail(tag,i)
     if i==141 and 's14' in c.pics:x+=7
     if i==148:x-=6
     return f,h,(q,x,y)
    def fresh_panel(tag):
     for k in range(7):
      f,h=snap(tag)
      if allowed(f.bgr) and h.time_ms:return f,h
      sleep(.036)
     return f,h
    def sequence():
     sleep(.53)
     detail("s1",108)
     if not wait_for(108,0,85500,10):return
     sleep(.511)
     move(-.974,.178,.385)
     detail("s2",109)
     if not wait_for(109,2,74300,6):return
     sleep(.55)
     f,h=fresh_panel('two')
     if not h.time_ms or not allowed(f.bgr) or h.score!=200:return
     p.tap('square',.094)
     sleep(3.88)
     for j in range(24):
      f,h=snap('reset'+str(j))
      if allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     move(-.976,.127,.208)
     detail("s3",110)
     if not wait_for(110,3,64200,6):return
     sleep(.53)
     move(.705,-.705,.26)
     detail("s4",116)
     if not wait_for(116,4,57700,5):return
     sleep(.457)
     move(-.999,0,.26)
     detail("s5",114)
     if not wait_for(114,5,56500,6):return
     sleep(.51)
     f,h=fresh_panel('five')
     if not h.time_ms or not allowed(f.bgr):return
     p.tap('square',.094)
     sleep(3.88)
     for j in range(24):
      f,h=snap('reset2'+str(j))
      if allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     move(.871,-.32,.19)
     detail("s6",120)
     if not wait_for(120,6,58200,5):return
     sleep(.479)
     f,h=snap("six")
     if not h.score or h.score<700:return
     move(-.997,.035,.194)
     detail("s7",118)
     if not wait_for(118,7,55000,5):return
     sleep(.529)
     move(.998,.041,.262)
     detail("s8",121)
     if not wait_for(121,8,50800,5):return
     sleep(.504)
     move(.385,-.679,.189)
     detail('s9',122)
     if not wait_for(122,9,33500,6):return
     sleep(.55)
     move(.99,.158,.225)
     detail('s10',135)
     if not wait_for(135,10,28500,10):return
     sleep(.55)
     for j in range(64):
      f,h=snap("ten"+str(j))
      if j>32 and allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     move(-.982,-.118,.635)
     detail('s11',139)
     if not wait_for(139,11,26600,10):return
     sleep(.347)
     move(.958,-.066,.193)
     detail('s12',141)
     if not wait_for(141,12,24900,6):return
     sleep(.352)
     move(.94,0,.189)
     detail('s13',141)
     if not wait_for(141,13,22000,6):return
     sleep(.341)
     move(-.985,0,.176)
     detail('s14',141)
     for j in range(40):
      f,h,(q,x,y)=detail('slide14_'+str(j),141)
      if h.time_ms and h.time_ms<25350:break
      if not h.time_ms or not allowed(f.bgr) or q<.76:
       sleep(.066);continue
      if h.time_ms < 20600:return
      if abs(y-360)>6 or x>644:
       if abs(x-640)>125 or abs(y-360)>48:return
       slide(x-640+18,y-360);continue
      if x>=634 and select_icon(141,6):break
      sleep(.039)
     else:return
     sleep(.19)
     f,h=fresh_panel('fourteen')
     if not h.time_ms or not allowed(f.bgr):return
     p.tap('square',.094)
     sleep(3.88)
     for j in range(24):
      f,h=snap('back'+str(j))
      if allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     move(.994,-.10,.40)
     detail("s15",175)
     if not wait_for(175,15,15300,5):return
     sleep(.34)
     move(.98,.09,.26)
     detail('s16',178)
     wait_for(178,16,16100,5)
     sleep(.294)
     detail('s18',114)
     used=set()
     for j in range(72):
      f,h,t=screen(18)
      if t is None or not allowed(f.bgr):
       sleep(.067);continue
      if t<7500:break
      q,x,y,i=max((*piece(f.gray,ind),ind) for ind in (114,116) if ind not in used)
      if q>.751 and abs(x-640)<136 and abs(y-360)<46:
       if turn(i,6):
        used.add(i)
        sleep(.201)
        if len(used)==1:break
      if j%5==0:c.pics['late'+str(j)]=f
      sleep(.081)
     f,h=fresh_panel('lastGroup')
     if not h.time_ms or not allowed(f.bgr):return
     if h.time_ms>9750:
      p.tap('square',.094)
      sleep(3.88)
      for j in range(24):
       f,h=snap('lastBack'+str(j))
       if allowed(f.bgr):break
       sleep(.083)
      if not allowed(f.bgr):return
     if 114 in used:move(.419,.866,.225)
     else:move(-.86,.495,.28)
     detail('s19',148)
     for j in range(14):
      f,h,(q,x,y)=detail("slide19_"+str(j),148)
      if not h.time_ms or not allowed(f.bgr) or q<.697:
       sleep(.037);continue
      if h.time_ms<5050:break
      if abs(y-360)>6 or x<635:
       if abs(x-640)>125 or abs(y-360)>60:break
       slide(x-640-26,y-360);continue
      if x<=646 and select_icon(148,7):break
      sleep(.02)
     sleep(.321)
     move(.986,-.121,.347)
     detail('s20',146)
     if not wait_for(146,20,1100,7):return
     sleep(.313)
     f,h=fresh_panel('penultimate')
     if not h.time_ms or not allowed(f.bgr) or h.time_ms<1400:return
     move(.919,-.392,.359)
     detail('s21',147)
     if not wait_for(147,21,860,11):return
     sleep(.459)
    pass
    sequence()
    break
   last=t
   sleep(.021)
 finally:
  p.release_all()
  sleep(.46)
  f,h=snap('end')
  if not getattr(c,'frozen',False) and (h.time_ms>700 if h.time_ms!=None else c.s.hud(f)):
   p.tap('options',.08)
   sleep(.9)
   f,h=snap('pause')
   print('confirmed paused',menu(f))
  c.save()