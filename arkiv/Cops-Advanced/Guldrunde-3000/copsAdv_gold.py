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
c=Session('copsAdvPlay')
ref=pic('copsAdvRetry')
pause=pic('copsAdvPause')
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
  mat=art(pic('copsSilverResult' if 'copsAdv'=='cops' else '104658_copsIntPlay/end' if 'copsAdv'=='copsInt' else 'copsAdvResultOne'))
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
     if i in (22,25,58,59,60,90,98,100,102):v=(v[0],v[1]+(-4 if i in (22,100,102) else 6 if i==98 else 3),v[2])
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
     while ms()-startx<7500:
      f,h,t=screen(idx)
      if t is not None:
       if t<too_late:return
       q,x,y=piece(f.gray,idx)
       if q>(.58 if idx in [18,19,20,21,22,23] else .526) and abs(x-640)<(132 if no>0 else 248) and abs(y-360)<100 and allowed(f.bgr):
        sleep(.044)
        if turn(idx,window):return True
      if int((ms()-startx)/160)%5==0:c.pics["waitSlot%d_%d"%(no,int((ms()-startx)/1000))]=f
      sleep(.068)
    
    def sequence():
     sleep(.81)
     if not wait_for(75,1,70000,15):return
     sleep(.41)
     move(-.996,.054,.254)
     detail("s2",74)
     if not wait_for(74,2,68100,15):return
     sleep(.55)
     move(-.945,-.264,.329)
     detail("s3",76)
     if not wait_for(76,3,59500,9):return
     sleep(.54)
     move(.728,-.686,.32)
     detail("s4",77)
     if not wait_for(77,4,55700,7):return
     sleep(.33)
     for k in range(6):
      f,h=snap("four"+str(k))
      if allowed(f.bgr):break
      sleep(.05)
     if h.time_ms is None or h.score is None or not allowed(f.bgr):return
     c.guard()
     p.tap('square',.094)
     sleep(3.83)
     for j in range(25):
      f,h=snap('break'+str(j))
      if allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     move(-.999,.016,.594)
     detail("s5",80)
     if not wait_for(80,5,48600,8):return
     sleep(.626)
     move(-.963,.275,.49)
     detail('s6',90)
     if not wait_for(90,6,46000,10):return
     sleep(.591)
     move(.594,-.803,.227)
     detail('s7',83)
     if not wait_for(83,7,37600,6):return
     sleep(.61)
     move(-.999,.004,.217)
     detail('s8',87)
     if not wait_for(87,8,35800,6):return
     sleep(.359)
     for k in range(6):
      f,h=snap("eight"+str(k))
      if allowed(f.bgr):break
      sleep(.05)
     if h.time_ms is None or h.score is None or not allowed(f.bgr):return
     c.guard()
     p.tap('square',.094)
     sleep(3.83)
     for j in range(25):
      f,h=snap('refresh'+str(j))
      if allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     move(.73,-.325,.162)
     detail('s9',95)
     if not wait_for(95,9,26000,5):return
     sleep(.538)
     detail('s10',85)
     if not wait_for(85,10,17000,8):return
     sleep(.56)
     move(-.96,.28,.18)
     detail('s11',83)
     if not wait_for(83,11,13200,6):return
     sleep(.592)
     move(.999,.01,.224)
     detail('s12',87)
     if not wait_for(87,12,10000,7):return
     sleep(.554)
     move(-.932,.349,.268)
     detail('s13',100)
     if not wait_for(100,13,17000,9):return
     sleep(4.06)
     for j in range(24):
      f,h=snap('lastbreak'+str(j))
      if allowed(f.bgr):break
      sleep(.083)
     if not allowed(f.bgr):return
     detail('s14',101)
     f,h=snap('from14')
     if not h.time_ms or h.time_ms<4000:return
     move(-.984,-.151,.524)
     detail('s15',101)
     if wait_for(101,15,4400,8):sleep(.568)
     f,h=snap('from15')
     if (h.score or 0)<3000 and (h.time_ms or 0)>2850:
      move(.943,-.317,.255)
      detail('s16',102)
      wait_for(102,16,1300,6)
     for j in range(59):
      f,h=snap("z"+str(j))
      if h.time_ms is None and h.score is None and j>4:break
      if h.time_ms and h.time_ms<400:break
      sleep(.333)
    move(.993,.101,.896)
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