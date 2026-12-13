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
     sleep(.065)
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
       q,x,y=piece(f.gray,idx)
       if q>({109:.68,110:.68,116:.635,118:.71,120:.731,139:.69,141:.773,121:.599}.get(idx,.565)) and abs(x-640)<(132 if no>0 else 248) and abs(y-360)<100 and allowed(f.bgr):
        sleep(.67 if idx==109 else .044)
        if turn(idx,window):return True
      if int((ms()-startx)/160)%5==0:c.pics["waitSlot%d_%d"%(no,int((ms()-startx)/1000))]=f
      sleep(.068)
    
    def sequence():
     sleep(.53)
     detail("s1",108)
     if not wait_for(108,0,85500,10):return
     sleep(.511)
     move(-.974,.178,.385)
     detail("s2",109)
     if not wait_for(109,2,74300,6):return
     sleep(.55)
     f,h=snap("two")
     if not h.time_ms or not allowed(f.bgr):return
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
     if not wait_for(116,4,57700,6):return
     sleep(.457)
     move(-.999,0,.26)
     detail("s5",114)
     if not wait_for(114,5,56500,6):return
     sleep(.51)
     f,h=snap("five")
     if not h.time_ms or not allowed(f.bgr):return
     p.tap('square',.094)
     sleep(3.88)
     for j in range(24):
      f,h=snap('reset2'+str(j))
      if allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     move(.857,-.068,.183)
     detail("s6",120)
     if not wait_for(120,6,57750,6):return
     sleep(.479)
     move(-.997,.035,.194)
     detail("s7",118)
     if not wait_for(118,7,55000,6):return
     sleep(.529)
     move(.998,.041,.262)
     detail("s8",121)
     if not wait_for(121,8,50800,6):return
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
     move(-.999,.004,.605)
     detail('s11',139)
     if not wait_for(139,11,26600,10):return
     sleep(.508)
     move(.96,-.131,.193)
     detail('s12',141)
     if not wait_for(141,12,24900,6):return
     sleep(.507)
     move(.94,0,.189)
     detail('s13',141)
     if not wait_for(141,13,22000,6):return
     sleep(.501)
     detail('s14',141)
     if not wait_for(141,14,17700,6):return
     sleep(.49)
    move(.989,-.066,.311)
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