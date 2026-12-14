"""Griffin 3-Point Advanced. Launch with spil.py from Restart Challenge."""
import json
import sys

import cv2 as cv
import numpy as np

import griffin_points as gp
from focus_meter import meter
from frames import BASE, ms, sleep, viewer
from lokale_filer import guard as check_stop
from session import Session
from ui import require_griffin_retry


def guard():
    check_stop()
    if (BASE / "STOP-3POINT").exists():
        raise KeyboardInterrupt


class Run(Session):
    def __init__(self):
        super().__init__('gPointPlay')
        self.input = []

    def guard(self):
        guard()

    def snap(self, p, key):
        return gp.snap(self, p, key)

    def save(self):
        self.dir.mkdir(parents=True, exist_ok=False)
        data = dict(events=self.events, inputs=self.input)
        (self.dir / 'status.json').write_text(json.dumps(data, default=float), encoding='utf-8')
        for key in ('after1', 'after2', 'after3', 'zoom3', 'final', 'unknown'):
            if key in self.pics:
                cv.imwrite(str(self.dir / (key + '.png')), self.pics[key].bgr)


class Control:
 def __init__(self,p,r):
  self.p=p;self.r=r
 def __getattr__(self,k):return getattr(self.p,k)
 def send(self,k,*args):
  guard();self.r.input.append([round(ms()-self.r.start,2),k,*args]);return getattr(self.p,k)(*args)
 def press(self,k):self.send('press',k)
 def release(self,k):self.send('release',k)
 def tap(self,k,t=.08):
  if k=='cross':
   return self.p.tap(k,t)
  if k=='options':
   guard()
   self.r.input.append([round(ms()-self.r.start,2),'press',k])
   self.p.tap(k,t)
   self.r.input.append([round(ms()-self.r.start,2),'release',k])
   return
  self.press(k)
  try:sleep(t)
  finally:self.release(k)
 def stick(self,k,x,y):self.send('stick',k,float(x),float(y))
def startpad(f):
 d=gp.dot(f)
 if gp.entry(f) and d and abs(d[0]-158)<=8 and abs(d[1]-641)<=9:return True
 if not d or abs(d[0]-158)>7 or abs(d[1]-640)>8:return False
 pix=f.rgb[320:500,484:799]
 return np.count_nonzero((pix[:,:,0]>210)&(pix[:,:,1]<191)&(pix[:,:,2]>106))>3400 and not gp.active(f)

def pointstart(c,p):
    first=gp.capture(p)
    sleep(.18)
    f=gp.capture(p)
    if first.key==f.key:
        raise ValueError('unchanged picture')
    require_griffin_retry(f, 'Advanced')
    c.guard()
    p.tap('cross',.085)
    c.did=True
    sleep(2.85)
    for i in range(47):
        f=gp.capture(p)
        if startpad(f) or gp.active(f):break
        sleep(.16)
    for i in range(490):
        c.guard()
        if not startpad(f):break
        if meter(f)==100:
            c.input.clear()
            return gp.approach(c,p)
        if i%36==0 or i in (10,26):p.tap('down')
        sleep(.263)
        f=gp.capture(p)
    c.snap(p,'unknown')
    raise ValueError('Check the start marker and Focus meter.')


def run():
    c=Run()
    try:
        with viewer() as live:
            if live.playing():raise RuntimeError('busy')
            p=Control(live,c)
            try:
                f=pointstart(c,p)
                full(c,p,f)
            finally:
                if c.did:live.release_all()
            gp.finish(c,p)
    finally:
        if c.did:c.save()


def card1(f,x,y):
 # White rear cards at Point 01 sometimes have only a lower bonus dot.
 for score,u,v in gp.patch_score(f,x,y):
  if 17<=v-y<=35:
   r,g,b=cv.split(f.rgb[y+15:y+61,x-9:x+10].astype(np.int16))
   mask=((r>g+13)&(r>b+11)&(g<150)&(r>39)).astype(np.uint8)
   _,_,stats,cen=cv.connectedComponentsWithStats(mask)
   dots=[(x+round(a)-9,y+15+round(t)) for (_,_,w,h,n),(a,t) in zip(stats[1:],cen[1:]) if 2<=w<=9 and 2<=h<=9 and 5<=n<=61 and abs(a-9)<=6]
   if not any(abs(v-k)<8 for j,k in dots):
    low=[(j,k) for j,k in dots if 40<=k-y<=57 and abs(j-u)<6]
    if low:
     u,v=low[0]
  yield score,u,v
def adjust(c,p,dx,dy,index=1,slow=False):
 force=(1.65 if slow else 1.09) if index==3 else 1.
 if index==3 and abs(dy)<=14:dy*=.82
 if abs(dx)<(2 if index==3 else 3):dx=0
 if abs(dy)<(2 if index==3 else 3):dy=0
 y=(1.87 if index==3 else 2.32)*dy
 mag=np.hypot(dx,y)
 if mag<1:return
 amplitude=mag*force
 if amplitude<73:
  t=.100
  a=max(.30,.9*(amplitude/87)**.306)
 elif amplitude<115:
  t=.128
  a=min(.955,.924*(amplitude/112)**.30)
 else:
  t=min(.284,.127+(amplitude-110)*.000538)
  a=.935
 c.guard()
 p.stick('right',dx*a/mag,y*a/mag)
 try:sleep(t)
 finally:p.stick('right',0,0)
 sleep(.165 if index==3 else .171)
def pickpoint(f,idx):
 scores=[];reserve=[]
 for x,y in gp.arrows(f):
  if not (101<y<452 and 143<x<1141):continue
  for s,a,b in (card1(f,x,y) if idx==1 else gp.patch_score(f,x,y)):
   if s>.66:scores.append((s,a,b))
   elif s>.56:reserve.append((s,a,b))
  for a,b in gp.rewards(f,x,y):reserve.append((.496,a,b))
 if scores or reserve:
  return min(scores or reserve,key=lambda a:abs(a[1]-640)+1.4*abs(a[2]-360)-194*a[0])[1:]
def work(c,p,f,index):
 if not gp.group(f):return
 c.guard();p.press('l2')
 try:
  sleep(.62 if index==1 else .513)
  f=c.snap(p,'t%d_a1'%index)
  start=ms();last=-3000;unseen=0;clicks=0
  until=start+[0,13700,13600,18700][index]
  for i in range(58):
   if not gp.group(f) or ms()>until:break
   point=pickpoint(f,index)
   if not point:
    unseen+=1
    if unseen>6:break
    cues=[(x,y) for x,y in gp.arrows(f) if 120<y<421 and 159<x<1125]
    if unseen in (2,4) and cues:
     x,y=min(cues,key=lambda v:abs(v[0]-640))
     if abs(x-640)>40:adjust(c,p,x-640,0,index)
     elif index!=3 and unseen==4:gp.walk(c,p,-.97,0,.343);sleep(.205)
    else:sleep(.055)
   else:
    unseen=0
    x,y=point
    dx=x-640;dy=y-360
    valid=abs(dx)<=[0,5,5,3][index] and abs(dy)<=[0,6,5,3][index]
    c.events.append(('step',index,round(ms()-start),dx,dy,len(gp.arrows(f)),int(valid)))
    if valid:
     if ms()-last<(620 if index==2 else 215):
      sleep(.049)
     else:
      if index==2:c.pics['bon2_%02d'%clicks]=f
      c.guard();p.tap('r2',.078 if index!=3 else .069)
      clicks+=1;last=ms()
      sleep([0,.222,.29,.184][index])
    else:
     adjust(c,p,dx,dy,index)
   f=c.snap(p,'pt%d_%d'%(index,i))
  print('Post',index,'seconds',round((ms()-start)/1000,3),'presses',clicks,'complete',not gp.group(f),flush=True)
 finally:p.release('l2')
 sleep(.098)


GRID=np.array([[-45,-24,20],[46,-24,42],[-100,0,20],[185,0,20],[109,14,42],[0,15,20],[-187,54,46],[-45,56,46],[-112,77,23],[79,77,23]])
def z_arrows(f):
 roi=f.rgb[85:535,81:1199]
 mask=cv.inRange(roi,(149,0,0),(255,92,93))
 st,ce=cv.connectedComponentsWithStats(cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((3,3),np.uint8)))[2:]
 pts=[(round(x)+81,round(y)+85) for (a,b,w,h,n),(x,y) in zip(st[1:],ce[1:]) if 9<=w<=23 and 4<=h<=14 and n>=26 and n<=159]
 return np.array(pts).reshape(-1,2)
def align(pts,ids,guess=None):
 if not len(pts) or not ids:return None,[]
 orig=GRID[ids,:2]
 offs=(pts[:,None,:]-orig[None,:,:]).reshape(-1,2)
 diff=np.square(pts[None,:,None,:]-orig[None,None,:,:]-offs[:,None,None,:]).sum(axis=3)
 loss=np.minimum(diff.min(axis=2),135.).sum(axis=1)
 if guess is not None:loss+=np.minimum(110,np.square(offs-guess).sum(axis=1)*.025)
 best=np.argmin(loss)
 valid=diff[best].min(axis=1)<=145
 mapped=diff[best].argmin(axis=1)[valid]
 if not len(mapped):return None,[]
 ref=np.median(pts[valid]-orig[mapped],axis=0)
 return ref,[(ids[j],int(x),int(y)) for j,(x,y) in zip(mapped,pts[valid])]

def through(c,p,f):
 if not gp.group(f):return
 c.guard();p.press('l2')
 try:
  sleep(.627)
  f=c.snap(p,'t3_a1')
  if not gp.group(f):return
  pts=z_arrows(f)
  if len(pts)<3 or np.ptp(pts[:,0])<281:
   p.tap('r3',.083);sleep(.79)
   f=c.snap(p,'zoom3')
   pts=z_arrows(f)
  if len(pts)<3:
   sleep(.16);f=c.snap(p,"ready3");pts=z_arrows(f)
  if len(pts)<3 or not gp.group(f):return
  ids=list(range(10))
  ref,pairs=align(pts,ids)
  if len(pairs)<3:return
  print('Zoom',len(pts),len(pairs),ref,flush=True)
  c.pics['fa5']=f
  focus=gp.focus(c,p,f)
  start=ms();last=-3000;unseen=0;clicks=0;chosen=None;recent=None;repeat=0;guess=ref
  for i in range(75):
   if not gp.active(f) or ms()-start>19100:break
   pts=z_arrows(f)
   ref,pairs=align(pts,ids,guess)
   if not len(pairs):
    if not gp.group(f):break
    unseen+=1
    if unseen>4:break
    sleep(.069)
    f=c.snap(p,'pt3_'+str(i))
    continue
   unseen=0
   visible=[a[0] for a in pairs]
   if recent is not None and recent not in visible and recent in ids:ids.remove(recent)
   if chosen not in visible:chosen=None
   if chosen is None:
    chosen=min(pairs,key=lambda v:abs(v[1]-640)+1.4*abs(v[2]+GRID[v[0],2]-360))[0]
   idx,x,y=next(t for t in pairs if t[0]==chosen)
   # Fixed bonus positions in 3-Point Advanced in R3 camera mode.
   dx=x+[-2,-2,0,2,-5,1,1,-1,1,1][idx]-640
   dy=y+int(GRID[idx,2])-360
   if recent==idx and repeat>=1:dy+=3
   slow=focus and ms()-start<5410
   valid=abs(dx)<=4 and abs(dy)<=4
   c.events.append(('step',3,round(ms()-start),dx,dy,len(pairs),int(valid)))
   c.events.append(('grid',i,idx,visible,x,y))
   guess=ref
   if valid:
    if ms()-last<(421 if slow else 305):
     sleep(.065)
    else:
     c.guard();p.tap('r2',.073);clicks+=1;last=ms();repeat=repeat+1 if recent==idx else 1;recent=idx
     sleep(.366 if slow else .26)
     if repeat>=3:break
   else:
    adjust(c,p,dx,dy,3,slow)
    guess=ref-np.array([dx,dy])*.87
   f=c.snap(p,'pt3_'+str(i))
  print('Post 3',round((ms()-start)/1000,3),'presses',clicks,'complete',not gp.group(f),flush=True)
 finally:p.release('l2')
 sleep(.156)


def last_and_finish(c,p,f):
 if not gp.active(f):return
 if (gp.dot(f) and len(gp.arrows(f))<=5) or not gp.group(f):
  a=gp.dot(f)
  if not (gp.at_third(f) or (a and 126<=a[0]<=192 and 631<=a[1]<=681)):return
  p.tap('l1',.084)
  sleep(.62)
  for j in range(10):
   f=c.snap(p,'desk3_'+str(j))
   if gp.group(f) and not gp.dot(f) and j>0:break
   if not gp.active(f):return
   if j==4 and gp.dot(f):p.tap('l1',.087)
   sleep(.066)
  if not gp.group(f):return
  if a and a[0]<148:
   gp.walk(c,p,-.97,.1,.326);sleep(.104);f=c.snap(p,'side3')
 if gp.group(f):
  through(c,p,f)
  f=c.snap(p,'after3')
  if not gp.group(f):
   sleep(.18);f=c.snap(p,'late3')
  if gp.active(f) and not gp.group(f) and (gp.line(f) or (gp.dot(f) and gp.dot(f)[1]>=683 and not gp.arrows(f))):
   gp.cross(c,p,f)

old3=gp.at_third
def table3(f):
 if old3(f):return True
 d=gp.dot(f)
 if not gp.active(f) or not d or not (126<=d[0]<=201 and 628<=d[1]<=681):return False
 score=max(gp.normscore(gp.contrast(f.gray[675:708,458:825]),gp.contrast(gp.source(a)[678:704,525:762])) for a in ('074419_gPointPlay/there3_0','075159_gPointPlay/there3_0'))
 return score>.59 or (134<=d[0]<=186 and 642<=d[1]<=677)
gp.at_third=table3
def full(c,p,f):
 if not gp.active(f):return
 Session.saw_start=True
 c.go_at=ms()
 f=gp.first(c,p,f)
 if f is None:return
 gp.tilt(c,p,-.808,.158);sleep(.172)
 f=c.snap(p,'lift')
 if not gp.group(f):return
 work(c,p,f,1);f=c.snap(p,'after1')
 if not gp.active(f) or gp.group(f):return
 f=gp.travel(c,p,f,2)
 if f is None:return
 if gp.at_second(f):f=gp.collect(c,p,f)
 if f is None or not gp.group(f):return
 work(c,p,f,2);f=c.snap(p,'after2')
 if gp.active(f) and gp.group(f) and len(gp.arrows(f))<2:
  sleep(.23);f=c.snap(p,'check2')
 if not gp.active(f) or gp.group(f):return
 f=gp.travel(c,p,f,3)
 if f is None:f=c.snap(p,'recheck')
 if gp.active(f):last_and_finish(c,p,f)


if __name__ == '__main__' and sys.argv[1:] == ['retry']:
    run()
