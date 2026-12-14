"""Rodgers Ranch, Hunting Master. Use the project launcher with Restart Challenge selected."""
import sys
import cv2 as cv
import numpy as np

from frames import BASE
import hunting_round as hr
import hunt_master as game


original_round=game.round_markers
def valid_art(a,z,w,bright=False):
 return [item for item in original_round(a,z,w,bright) if not (item[4]==155 and item[2]-w<314)]
game.round_markers=valid_art
base_preference=game.preference
def pick(item,extra,t,score,num):
 if item[3]=='B' and t>46500 and extra==3 and score==400:
  return item[1:3]
 return base_preference(item,extra,t,score,num)
game.preference=pick
base_align=game.align
def sunset(g):
 q,z,w=base_align(g)
 if q>=.84:return q,z,w
 ref=game.art(game.pic('163713_HMStick/alignmentLost'))
 vals=[]
 for x,y in [(752,85),(842,109),(702,156),(951,115),(775,177)]:
  tpl=ref[y:y+73,x:x+85]
  quality,(u,v)=cv.minMaxLoc(cv.matchTemplate(g[43:392,202:1200],tpl,cv.TM_CCOEFF_NORMED))[1::2]
  a,b=u+202-x+392,v+43-y-58
  if quality>.814 and -330<a<445 and -150<b<151:
   vals.append((quality,a,b))
   mates=[t for t in vals if abs(t[1]-a)<8 and abs(t[2]-b)<8]
   if len(mates)>1 and max(t[0] for t in mates)>.87:
    return round(max(t[0] for t in mates),3),round(np.median([t[1] for t in mates])),round(np.median([t[2] for t in mates]))
 return q,z,w
game.align=sunset
orig_three=game.opening_three
third_theme=cv.imread(str(BASE/'163815_HMStick/h19.jpg'),0)[333:382,605:665].copy()
def master_three(g,z,w):
 matched=orig_three(g,z,w)
 if matched:return matched
 for x0 in [460,725]:
  l,t=z+x0-30-28,w+318-22-17
  a=g[t:t+84,l:l+116]
  if a.shape!=(84,116):continue
  q,(x,y)=cv.minMaxLoc(cv.matchTemplate(a,third_theme,cv.TM_CCOEFF_NORMED))[1::2]
  if q>.74:return round(q,3),x+l+30,y+t+22,'R',109
game.opening_three=master_three
old_fixed=game.fixed_slots
mast_cards=[]
for frame,x,y in [(130,679,350),(143,634,355),(188,727,416)]:
 im=cv.imread(str(BASE/'163909_HMStick'/('h%d.jpg'%frame)),0)
 mast_cards.append(im[y-20:y+23,x-24:x+24])
def slot(g,z,w,t):
 yield from old_fixed(g,z,w,t)
 if 15900<t<25500 or t>32200 or t<4900:return
 own=[]
 for tpl in mast_cards:
  ll=max(289,z+393);tt=max(140,w+280)
  a=g[tt:min(510,w+413),ll:min(z+880,1162)]
  if a.shape[0]<43 or a.shape[1]<48:continue
  score,(u,v)=cv.minMaxLoc(cv.matchTemplate(a,tpl,cv.TM_CCOEFF_NORMED))[1::2]
  x,y=u+ll+24,v+tt+20
  if score>.80 and (t<15900 or abs(x-z-594)<30) and 301<y-w<367:
   own.append((round(score,3),x,y,'R',98))
 if own:yield max(own)
game.fixed_slots=slot
def last_pick(item,extra,t,score,num):
 if item[3]=='B' and 7800<t<14700 and abs(item[1]-640)<460:
  if item[4]==157 and extra>=2:return item[1:3]
  if t<11200 and item[4] in (157,142,155) and extra>0:return item[1:3]
 return pick(item,extra,t,score,num)
game.preference=last_pick
def score_card(item,extra,t,score,num):
 v,x,y,k,j=item
 if k=='B' and 46000<t<56000 and extra==3 and score==400:
  return x,y-23
 if k=='B' and 38500<t<=46000 and num and 3<=num<=9 and extra<3 and j==155:
  return x,y-30
 if k=='B' and (31000<t<38500 or (38500<t<41800 and score>=2000)) and num and num>=2 and j in (155,157):
  if extra<2:return x,y-42
  return (x,y-24) if extra<4 and t>32100 else (x,y)
 if k=='B' and t<15000 and extra>=2:return x,y
 return last_pick(item,extra,t,score,num)
game.preference=score_card
orig_open=game.opening_align
def board_at_start(g):
 get=orig_open(g)
 if get[0]>=.87:return get
 ref=game.art(game.pic('164322_HMStick/preview'))
 r=g[30:394,:1080]
 conf,(px,py)=cv.minMaxLoc(cv.matchTemplate(r,ref[130:230,170:270],cv.TM_CCOEFF_NORMED))[1::2]
 if conf>=.89:return conf,px-170-243,py+30-130+18
 return get
game.opening_align=board_at_start
def high_score(item,extra,t,score,num):
 v,x,y,k,j=item
 if k=='B' and t>34000 and extra==3 and abs(x-640)>6:
  return x,y
 if k=='B' and 31400<t<41000 and extra==3 and (not num or num<5 or abs(x-640)>4):return x,y
 if k=='B' and 8000<t<15100 and j in (155,157,142) and extra>0:return x,y
 return score_card(item,extra,t,score,num)
game.preference=high_score
right_before=game.fixed_slots
two_cards=[]
for tag,x,y,rx,ry,kind,j,early,late in [
 ('h35',640,380,291,414,'L',16,53100,45300),
 ('h131',1015,374,720,370,'S',72,36800,26000)]:
 f=cv.imread(str(BASE/'164450_HMStick'/(tag+'.jpg')),0)
 two_cards.append((f[y-51:y+6,x-33:x+13],rx,ry,kind,j,early,late))
def twocards(g,z,w,t):
 yield from right_before(g,z,w,t)
 for ref,rx,ry,kind,j,early,late in two_cards:
  if not late<t<early:continue
  l,r=max(185,rx+z-126),min(1150,rx+z+91)
  a,b=max(140,ry+w-89),min(516,ry+w+40)
  if b-a<57 or r-l<46:continue
  value,(u,v)=cv.minMaxLoc(cv.matchTemplate(g[a:b,l:r],ref,cv.TM_CCOEFF_NORMED))[1::2]
  if value>.763:
   yield (round(value,3),u+l+33,v+a+51,kind,j)
game.fixed_slots=twocards
third_pair=game.opening_three
right_card=cv.imread(str(BASE/'164655_HMStick/h27.jpg'),0)[337:389,822:890].copy()
def sharp_three(g,z,w):
 matched=third_pair(g,z,w)
 if matched:return matched
 for x0 in [720,460]:
  l,t=z+x0-34-36,w+318-24-19
  a=g[t:t+90,l:l+140]
  if a.shape!=(90,140):continue
  q,(x,y)=cv.minMaxLoc(cv.matchTemplate(a,right_card,cv.TM_CCOEFF_NORMED))[1::2]
  if q>.74:return round(q,3),x+l+34,y+t+24,'R',109
game.opening_three=sharp_three
orig_focus=game.focus_ui
def focus_window(t,count,score,kind,rx,num):
 return 0 if 30000<t<37000 and rx>825 else orig_focus(t,count,score,kind,rx,num)
game.focus_ui=focus_window
safe_basic=game.round_markers
def wider(a,z,w,bright=False):
 ok=safe_basic(a,z,w,bright)
 if ok:return ok
 return [i for i in original_round(a,z,w,bright,far_right=True) if 669<i[1]-z<722 and 301<i[2]-w<=351 and i[4]==155]
game.round_markers=wider

# Only the fixed scenery is stable on the left of the board.
old_tiles=game.stage_tiles
def fixed_tiles(g,z,w):
 return [(patch,x,y) for patch,x,y in old_tiles(g,z,w) if x+z>=471 and y+w>=36 and x+z<1145]
game.stage_tiles=fixed_tiles

older_mids=game.midday_refs
@game.lru_cache(maxsize=1)
def night_mids():
 lst=[]
 for file,z,w,x,y in [('170206_HMStick/h227',269,-4,444,148),('170206_HMStick/alignmentLost',353,57,446,148),('170104_HMStick/h4',185,-31,436,152),('165632_HMStick/h1',177,-33,446,160),('165632_HMStick/h6',58,6,545,168),('165632_HMStick/h16',168,74,431,149),('165632_HMStick/h11',-107,41,588,172),('165632_HMStick/alignmentLost',-243,12,439,155),('165632_HMStick/alignmentLost',-243,12,646,145),('165632_HMStick/h56',201,7,441,165),('165524_HMStick/alignmentLost',390,-59,416,164),('165524_HMStick/h38',-50,28,545,164),('165524_HMStick/view',49,149,534,157),('165347_HMStick/h55',389,-41,441,160)]:
  g=cv.imread(str(BASE/(file+'.jpg')),0) if (BASE/(file+'.jpg')).exists() else game.art(game.pic(file))
  lst.append((g[y+w:y+w+76,x+z:x+z+88].copy(),x,y,z))
 return lst+list(older_mids())
game.midday_refs=night_mids

# Keep a shortlist of previous game sprites for the same phase on the Master timer.
arcades=[]
def use_arcade_clip(folder,tag,x,y,z,w,kind,j,high,low,offset):
 a=cv.imread(str(BASE/folder/(tag+'.jpg')),0)
 l,r,u,b=offset
 arcades.append((a[y-u:y+b,x-l:x+r].copy(),x-z,y-w,kind,j,high,low,l,r,u,b))
use_arcade_clip('165742_HMStick','h43',635,365,374,-56,'L',16,53300,45000,(54,20,71,19))
use_arcade_clip('165632_HMStick','h25',675,372,423,-47,'L',16,53300,45000,(54,20,71,19))
use_arcade_clip('165742_HMStick','h218',640,389,-23,75,'B',155,12800,3100,(34,33,83,11))
use_arcade_clip('165742_HMStick','h227',680,374,19,58,'B',155,12800,3100,(34,33,83,11))
prior_slots=game.fixed_slots
def scored_clips(g,z,w,t):
 yield from prior_slots(g,z,w,t)
 for tpl,rx,ry,k,j,high,low,l,r,u,b in arcades:
  if not low<t<high:continue
  x0,y0=z+rx,w+ry
  left,top=max(140,x0-l-66),max(110,y0-u-39)
  area=g[top:min(531,y0+b+41),left:min(1180,x0+r+66)]
  if area.shape[0]<tpl.shape[0] or area.shape[1]<tpl.shape[1]:continue
  q,(a,d)=cv.minMaxLoc(cv.matchTemplate(area,tpl,cv.TM_CCOEFF_NORMED))[1::2]
  if q>=.744:yield round(q,3),left+a+l,top+d+u,k,j
game.fixed_slots=scored_clips
old_highscore=game.preference
def fast_end(item,extra,t,score,num):
 v,x,y,k,j=item
 if k=='B' and t<9600 and extra>=1:return x,y
 if k=='B' and 17200<t<30500 and extra>=3 and j==155 and t<24800:return x,y
 return old_highscore(item,extra,t,score,num)
game.preference=fast_end

chain_reacquire=game.reacquire
def icon_reference(g,previous):
 if previous:
  for ref,rx,ry,k,j,high,low,l,r,u,b in arcades[:2]:
   if k!='L':continue
   area=g[241:454,399:762]
   q,(a,d)=cv.minMaxLoc(cv.matchTemplate(area,ref,cv.TM_CCOEFF_NORMED))[1::2]
   if q>=.80:
    x,y=399+a+l,241+d+u
    if 551<x<711 and 302<y<425:return round(max(.86,q),3),x-259,y-421
 return chain_reacquire(g,previous)
def in_phase(g,previous,t):
 if previous and 45100<t<53150:return icon_reference(g,previous)
 return chain_reacquire(g,previous)

game.in_phase=in_phase


old_before=game.preference
def mid_end(item,extra,t,score,num):
 v,x,y,k,j=item
 if k=='B' and 30500<t<39900 and extra>=3 and t<35950:return x,y
 return old_before(item,extra,t,score,num)
game.preference=mid_end

# Two alternatives for each of the last skunk and raccoon pop-ups.
for f,n,x,y,z,w in [('170206_HMStick','h227',737,371,269,-4),('164450_HMStick','h200',770,440,49,76)]:
 for rx in [459,724]:
  use_arcade_clip(f,n,x,y,x-rx,w,'S',72,18500,8500,(39,13,51,5))
for rx in [470,666]:
 use_arcade_clip('164450_HMStick','h235',642,362,642-rx,11,'R',43,16250,5400,(35,36,23,36))
late_templates=[]
for file,kind,x,y in [('170206_HMStick/h227','jpg',860,346),('164450_HMStick/h200','jpg',638,415),('170206_HMStick/alignmentLost','png',943,404)]:
 f=cv.imread(str(BASE/(file+'.'+kind)),0)
 late_templates.append(f[y-103:y+9,x-39:x+39].copy())
def late_reference(g,t):
 if not 8300<t<17800:return
 for tpl in late_templates:
  q,(u,v)=cv.minMaxLoc(cv.matchTemplate(g[145:484,283:1050],tpl,cv.TM_CCOEFF_NORMED))[1::2]
  if q>.835:
   a,b=u+283+39-590,v+145+103-344
   if -306<a<427 and -123<b<139:return round(max(.86,q),3),a,b
game.late_reference=late_reference


former=game.preference
def late_bonus(item,extra,t,score,num):
 if 7800<t<17300 and item[3]=='B' and (score>=8000 or extra>=1):return item[1:3]
 return former(item,extra,t,score,num)
game.preference=late_bonus

# The large bonus icon is pale when Focus is active.
foc=cv.imread(str(BASE/'170547_HMStick/alignmentLost.png'),0)
late_templates.append(foc[310:422,595:673].copy())
old_cards=game.fixed_slots
def focus_cards(g,z,w,t):
 yield from old_cards(g,z,w,t)
 if 4800<t<16500:
  hit=late_reference(g,t)
  if hit:yield hit[0],hit[1]+590,hit[2]+344,'B',157
game.fixed_slots=focus_cards


older_end=game.preference
def extra_end(item,extra,t,score,num):
 v,x,y,k,j=item
 if k=='B' and 3400<t<16350 and num:
  if score>=9500 or num<2:return x,y
  if j==157 and t>=8850:
   if extra>=4:return x,y
   return (x,y-50) if extra<2 else (x,y-29)
  if j==155 and t<10900:
   if extra>=3 or t<4100:return x,y
   return (x,y-36) if extra<2 else (x,y-26)
 return older_end(item,extra,t,score,num)
game.preference=extra_end

# The centre popup is short lived. Take the smaller ones when they appear.
def rapid_bonus(item,extra,t,score,num):
 v,x,y,k,j=item
 if k=='B' and 7300<t<17300 and j==157:
  if score>=7950 or extra>=1 or t<11700:return x,y
  return x,y-49
 if k=='B' and 1800<t<12200 and j in (155,156,142,146,157):
  if score>=9500 or extra>=3 or t<2650:return x,y
  return (x,y-34) if extra<2 else (x,y-24)
 return extra_end(item,extra,t,score,num)
game.preference=rapid_bonus
def last_focus(t,count,score,kind,rx,num):
 if t<18500:return 0
 return focus_window(t,count,score,kind,rx,num)
game.focus_ui=last_focus


last_stage=game.preference
def fourth_stage(item,extra,t,score,num):
 v,x,y,k,j=item
 if k=='B' and 17700<t<30800 and extra>=3 and (t<25600 or x<630 or abs(y-360)>45):return x,y
 return last_stage(item,extra,t,score,num)
game.preference=fourth_stage

use_arcade_clip('170741_HMStick','h222',523,433,52,63,'S',72,16900,9800,(12,17,51,3))
use_arcade_clip('170741_HMStick','h224',519,393,49,23,'S',72,16900,9800,(12,17,51,3))
def late_small(g,z,w,t):
 real=[]
 for tpl,rx,ry,k,j,high,low,l,r,u,b in arcades:
  if k!='S' or not low<t<high:continue
  left,top=max(272,z+rx-l-40),max(175,w+ry-u-20)
  part=g[top:min(498,w+ry+b+23),left:min(1162,z+rx+r+44)]
  if min(part.shape)<1 or part.shape[0]<tpl.shape[0] or part.shape[1]<tpl.shape[1]:continue
  q,(a,d)=cv.minMaxLoc(cv.matchTemplate(part,tpl,cv.TM_CCOEFF_NORMED))[1::2]
  if q>=.795:real.append((round(q,3),left+a+l,top+d+u,k,j))
 return sorted(real,reverse=True)[:1]
game.late_small=late_small


if __name__ == '__main__' and sys.argv[1:] == ['retry']:
    hr.run()
