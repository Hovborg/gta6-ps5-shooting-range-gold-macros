"""Game-specific artwork on the GTA VI Story Mode Cops & Robbers score screen."""
from advanced import pic,art
from ui import *
from functools import lru_cache
sys.path.insert(0,str(ROOT/'work/arcade_score'))
from arcade_score import read_hud
def chud(a):
 h=read_hud(a)
 if h.time_ms is not None:return h
 b=a.copy();b[40:,1110:]=a[:-40,1110:]
 return read_hud(b)
def allowed(a):
 g=art(a)
 ref=art(pic('100617_copsPlay/m25'))
 return (similar(g,(1116,477,1209,502),ref)>.69 and
         similar(g,(1180,679,1261,704),ref)>.69 and
         chud(a).time_ms is not None)
stickers=[
 ('101056_copsPlay/b',715,346,52,29,77),
 ('100921_copsPlay/a30',997,280,26,15,53),
 ('100921_copsPlay/a66',870,264,24,14,55),
 ('101256_copsPlay/u1_1',605,353,32,14,54),
 ("101340_copsPlay/u2_1",602,355,25,14,54),
 ("101340_copsPlay/n10",405,365,31,17,60),
 ("101340_copsPlay/n22",400,337,20,11,45),
 ("101502_copsPlay/u5_3",641,361,34,16,63),
 ("101557_copsPlay/n0",686,325,20,10,49),
 ("101557_copsPlay/n13",679,327,19,11,45),
 ("101557_copsPlay/n32",727,325,18,11,46),
 ("101557_copsPlay/n51",975,207,14,9,36),
 ("101557_copsPlay/n66",973,279,24,16,56),
 ("101704_copsPlay/waitSlot7_2",650,342,17,10,39),
 ("101704_copsPlay/waitSlot7_10",645,420,28,15,51),
 ("101018_copsPlay/a4",568,289,51,27,64),
 ("102300_copsPlay/u12_0",646,356,28,15,51),
 ("102128_copsPlay/last11",514,430,23,14,54),
]
def decorate(g):
 return cv.subtract(g,cv.GaussianBlur(g,(0,0),3.1),dtype=cv.CV_32F)
@lru_cache(maxsize=32)
def cut(i):
 tag,x,y,w,t,b=stickers[i]
 return decorate(art(pic(tag))[y-t-9:y+b+9,x-w-9:x+w+9])[9:-9,9:-9]
def piece(g,i):
 return max(one(g,j) for j in {0:(0,15),1:(1,3),2:(2,4,17),5:(5,7),6:(6,8,9,10),11:(11,13),12:(12,14,16)}.get(i,(i,)))
def one(g,i):
 _,_,_,w,t,b=stickers[i]
 l=159;u=90
 area=decorate(g[u:585,l:1121])
 _,q,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(area,cut(i),cv.TM_CCOEFF_NORMED))
 return round(q,3),x+l+w,y+u+t
