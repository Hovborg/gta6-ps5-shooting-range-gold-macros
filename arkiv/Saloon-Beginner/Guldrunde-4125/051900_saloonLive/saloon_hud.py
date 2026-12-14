"""Saloon screen readers used in this round. No controller access."""
from functools import lru_cache

from arcade_score import Hud, _milliseconds, _time_digits, _white, read_hud
from cops import chud as base_hud
from frames import BASE, cv, np
from roedt_ur import extra_red
from ui import similar


@lru_cache(maxsize=1)
def cycle_icons():
    return [cv.imread(str(BASE/'023820_gold13'/(q+'.png')),0)[16:38,1219:1237] for q in ('6bonusPts','6c')]


def intermission(a):
    from ui import normscore
    g=cv.cvtColor(a[16:38,1219:1237],cv.COLOR_BGR2GRAY)
    zero,full=cycle_icons()
    return normscore(g,zero)>.972 and normscore(g,zero)>normscore(g,full)


def hud_on_bright_background(a):
 # Når søjlen er bag uret, går hvid maling i ét med tallene. Bevar kun
 # isolerede tegn i den rigtige højde og læs med den normale talgenkendelse.
 out=a.copy()
 for x,y,w,height,hlo,hhi,wmax in [(1148,593,116,43,23,27,15),(1154,634,105,30,14,17,10)]:
  region=out[y:y+height,x:x+w]
  _,ids,stats,_=cv.connectedComponentsWithStats(_white(region,171).astype('uint8'))
  good=[i for i,(l,t,b,h,_) in enumerate(stats) if i and 0<l and l+b<w and
        ((abs(t-7)<=1 and hlo<=h<=hhi and 3<=b<=wmax) or (y==634 and b<=5 and h<=5))]
  region[~np.isin(ids,good)]=0
 return read_hud(out)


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
 if (h.time_ms is None or h.score is None or h.score%25) and np.count_nonzero(_white(a[594:660,1150:1256]))>1300:
  alt=hud_on_bright_background(a)
  if (alt.time_ms and alt.score is not None and alt.multiplier and alt.score%25==0
      and h.time_ms in (None,alt.time_ms) and h.multiplier in (None,alt.multiplier)
      and (h.score in (None,alt.score) or h.score%25)):
   return alt
 if h.time_ms is not None:return h
 score=read_hud(a)
 if score.score is None or not score.multiplier:return h
 b=a.copy()
 b[580:630,1100:]=a[620:670,1100:]
 t=extra_red(b) or red_digits(a)
 return Hud(score.score,score.multiplier,t) if t is not None else h


def panel(frame):
    h=chud(frame)
    if h.score is None or h.time_ms is None:
        native=read_hud(frame)
        if native.score is not None and native.score%25==0 and h.score in (None,native.score):
            return native
    return h


@lru_cache(maxsize=1)
def ref(s):
 return cv.imread(str(BASE/(s+'.png')),0)


def same(f,tag,box,t=.83):return similar(f.gray,box,ref(tag))>t


def result_pause(f):
 return (same(f,'zaPauseEnd1',(16,17,273,184),.93)
         and same(f,'zaPauseEnd1',(25,200,189,438),.91)
         and same(f,'zaPauseEnd1',(966,663,1265,703),.91))
