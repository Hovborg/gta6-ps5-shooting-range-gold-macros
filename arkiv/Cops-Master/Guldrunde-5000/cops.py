"""Game-specific artwork on the GTA VI Story Mode Cops & Robbers score screen."""
from advanced import pic,art
from ui import *
from functools import lru_cache
sys.path.insert(0,str(ROOT/'work/arcade_score'))
from arcade_score import read_hud,Hud
sys.path.insert(0,str(ROOT/'work/arcade_ur'))
from arkade_ur import extra_ms
sys.path.insert(0,str(ROOT/'work/roedt_ur'))
from roedt_ur import extra_red
def chud(a):
 h=read_hud(a)
 if h.time_ms is not None:return h
 b=a.copy();b[40:,1110:]=a[:-40,1110:]
 j=read_hud(b)
 if j.time_ms is not None:return j
 for panel,gap in [(h,0),(j,40)]:
  if panel.score is not None and panel.multiplier:
   t=extra_ms(a,gap)
   if t is not None and 0<=t<=90000:return Hud(panel.score,panel.multiplier,t)
 if j.score is not None and j.multiplier:
  t=extra_red(a)
  if t is not None:return Hud(j.score,j.multiplier,t)
 return j
def allowed(a):
 g=art(a)
 ref=art(pic('100617_copsPlay/m25'))
 label = similar(g,(1116,477,1209,502),ref)>.69
 if not label:
  label = similar(g,(1107,477,1201,502),art(pic('105534_copsIntPlay/win58')))>.76
 if not label:
  # On Advanced the game inserts a "Penalties" row below "Bullseyes".
  new=art(pic('110551_copsAdvPlay/a10'))
  label=(similar(g,(1116,477,1209,502),new)>.74 and
          (similar(g,(1116,439,1209,464),new)>.72 or 
           similar(g,(1106,439,1199,464),np.roll(new,-10,axis=1))>.72))
 return (label and
         (similar(g,(1180,679,1261,704),ref)>.69 or
          normscore(contrast(g[679:704,1180:1261]),contrast(art(pic('122621_copsMasterPlay/waitSlot0_1'))[679:704,1180:1261]))>.91) and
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
 ("102714_copsIntPlay/a14",314,437,26,15,51),
 ("102714_copsIntPlay/a14",519,438,27,15,50),
 ("102714_copsIntPlay/a40",468,408,17,10,42),
 ("102714_copsIntPlay/a47",353,412,16,10,39),
 ("102749_copsIntPlay/a25",648,387,23,13,44),
 ("102749_copsIntPlay/a25",356,356,18,11,45),
 ("102749_copsIntPlay/a51",240,389,28,15,48),
 ("102749_copsIntPlay/a60",516,385,29,14,46),
 ("102749_copsIntPlay/a14",693,380,23,13,44),
 ("103057_copsIntPlay/second18",641,359,30,15,54),
 ("103057_copsIntPlay/second19",645,359,25,14,54),
 ("103057_copsIntPlay/check20",636,362,17,10,42),
 ("103057_copsIntPlay/waitSlot2_3",509,363,17,10,41),
 ("103240_copsIntPlay/u22_3",638,359,23,14,52),
 ("103240_copsIntPlay/waitSlot4_6",622,357,23,13,51),
 ("103240_copsIntPlay/waitSlot4_6",320,333,17,11,26),
 ("103340_copsIntPlay/waitSlot5_5",599,396,31,16,34),
 ("103340_copsIntPlay/waitSlot5_5",915,388,26,13,54),
 ("103142_copsIntPlay/a93",605,222,25,14,55),
 ("103142_copsIntPlay/a93",759,150,25,13,53),
 ("103457_copsIntPlay/waitSlot2_0",629,355,18,10,47),
 ("103457_copsIntPlay/waitSlot2_3",502,357,16,5,50),
 ("103431_copsIntPlay/s8",670,392,25,12,43),
 ("103545_copsIntPlay/s6",575,358,20,11,45),
 ("103545_copsIntPlay/waitSlot5_6",438,395,29,17,51),
 ("103545_copsIntPlay/waitSlot5_6",742,391,28,15,51),
 ("103910_copsIntPlay/second22",633,361,23,14,54),
 ("103910_copsIntPlay/second23",636,359,20,10,47),
 ("103910_copsIntPlay/second24",640,356,30,17,50),
 ("103910_copsIntPlay/waitSlot7_2",617,350,29,17,51),
 ("104020_copsIntPlay/second36",638,362,26,15,54),
 ("104020_copsIntPlay/u36_1",796,285,26,14,52),
 ("104114_copsIntPlay/waitSlot0_1",674,362,31,16,63),
 ("104114_copsIntPlay/waitSlot0_2",893,362,26,13,48),
 ("104209_copsIntPlay/u21_1",634,359,20,11,45),
 ("104209_copsIntPlay/s4",648,361,20,11,44),
 ("104309_copsIntPlay/u36_1",650,363,26,15,54),
 ("104309_copsIntPlay/u36_1",805,285,26,15,51),
 ("104309_copsIntPlay/second23",639,361,18,11,45),
 ("104309_copsIntPlay/s5",626,361,22,12,44),
 ("104439_copsIntPlay/waitSlot8_4",533,356,22,6,40),
 ("103836_copsIntPlay/a45",476,337,20,10,42),
 ("103836_copsIntPlay/a45",515,337,18,10,42),
 ("104658_copsIntPlay/u59_4",603,363,20,11,45),
 ("104658_copsIntPlay/u59_4",640,359,18,11,41),
 ("104658_copsIntPlay/u59_0",641,364,18,10,40),
 ("104530_copsIntPlay/u37_0",665,339,26,13,51),
 ("105827_copsIntPlay/waitSlot2_1",630,355,17,11,45),
 ("105708_copsIntPlay/second58",649,360,22,12,48),
 ("105708_copsIntPlay/second59",646,362,19,10,42),
 ("105708_copsIntPlay/second59",686,358,16,11,42),
 ("105916_copsIntPlay/s6",635,361,18,11,45),
 ("105916_copsIntPlay/waitSlot5_1",633,357,18,10,46),
 ("110134_copsIntPlay/s5",637,360,21,12,52),
 ("110134_copsIntPlay/waitSlot4_0",621,361,22,12,51),
 ("110134_copsIntPlay/second22",636,360,22,13,51),
 ("110715_copsAdvPlay/a3",602,405,52,30,82),
 ("110715_copsAdvPlay/a20",814,401,50,29,79),
 ("110715_copsAdvPlay/a45",534,384,31,16,56),
 ("110715_copsAdvPlay/a45",658,334,25,14,55),
 ("110715_copsAdvPlay/a10",706,409,50,30,78),
 ("110715_copsAdvPlay/a10",817,402,46,26,78),
 ("110821_copsAdvPlay/a22",515,344,33,18,57),
 ("110821_copsAdvPlay/a30",516,346,35,19,60),
 ("110821_copsAdvPlay/a68",341,353,17,10,42),
 ("110925_copsAdvPlay/a3",706,358,17,10,42),
 ("110925_copsAdvPlay/a34",750,345,15,10,36),
 ("110925_copsAdvPlay/a68",743,349,26,16,56),
 ("110925_copsAdvPlay/a91",708,360,18,11,45),
 ("110925_copsAdvPlay/a91",805,363,18,11,45),
 ("111142_copsAdvPlay/check75",635,360,50,27,76),
 ("111117_copsAdvPlay/s2",630,366,51,27,77),
 ("111006_copsAdvPlay/a22",824,389,27,15,51),
 ("111006_copsAdvPlay/a61",901,357,16,10,40),
 ("111006_copsAdvPlay/a61",986,361,16,10,40),
 ("111347_copsAdvPlay/s8",458,360,17,11,45),
 ("111347_copsAdvPlay/second83",639,361,18,11,46),
 ("111444_copsAdvPlay/a2",608,359,15,7,37),
 ("111444_copsAdvPlay/a16",608,360,15,7,36),
 ("111444_copsAdvPlay/a34",603,355,25,15,54),
 ("111854_copsAdvPlay/a22",657,367,21,12,48),
 ("111854_copsAdvPlay/a30",710,366,21,12,43),
 ("111854_copsAdvPlay/a40",633,361,28,15,51),
 ("111854_copsAdvPlay/a55",284,352,24,14,54),
 ("111854_copsAdvPlay/a72",387,338,16,10,37),
 ("111854_copsAdvPlay/a94",320,350,18,11,39),
 ("112330_copsAdvPlay/s15",521,323,32,17,60),
 ("112330_copsAdvPlay/s15",640,309,18,11,45),
 ("112330_copsAdvPlay/waitSlot15_4",595,315,18,10,46),
 ("112223_copsAdvPlay/u98_0",635,363,29,16,57),
 ("112834_copsMasterPlay/a3",760,348,34,17,68),
 ("112834_copsMasterPlay/a36",524,367,25,14,52),
 ("112834_copsMasterPlay/a61",441,373,21,12,51),
 ("112834_copsMasterPlay/a30",553,373,22,12,44),
 ("112834_copsMasterPlay/a55",391,379,19,10,46),
 ("112834_copsMasterPlay/a68",454,369,19,10,46),
 ("113251_copsMasterPlay/s4",617,334,18,10,38),
 ("113251_copsMasterPlay/second83",636,354,18,10,43),
 ("113251_copsMasterPlay/s4",740,335,19,10,41),
 ("113251_copsMasterPlay/four",759,357,18,10,41),
 ("113154_copsMasterPlay/a3",474,357,13,9,37),
 ("113154_copsMasterPlay/a10",478,359,13,9,37),
 ("113154_copsMasterPlay/a3",554,355,14,9,39),
 ("113154_copsMasterPlay/a26",587,357,14,9,40),
 ("113154_copsMasterPlay/a67",610,356,18,11,45),
 ("113520_copsMasterPlay/waitSlot4_1",815,335,19,11,45),
 ("113520_copsMasterPlay/second110",627,355,22,12,44),
 ("113615_copsMasterPlay/waitSlot6_5",722,357,13,7,40),
 ("113615_copsMasterPlay/u118_4",704,360,13,6,40),
 ("113717_copsMasterPlay/s7",684,367,14,9,38),
 ("113717_copsMasterPlay/u120_0",750,368,14,9,38),
 ("113615_copsMasterPlay/u118_4",639,365,14,8,36),
 ("113615_copsMasterPlay/second116",635,356,19,10,42),
 ("113953_copsMasterPlay/waitSlot6_5",653,355,13,9,38),
 ("113953_copsMasterPlay/waitSlot6_4",664,354,13,8,36),
 ("113953_copsMasterPlay/u120_1",637,361,12,10,38),
 ("114027_copsMasterPlay/a28",660,332,18,11,45),
 ("114027_copsMasterPlay/a59",751,344,28,16,56),
 ("114458_copsMasterPlay/waitSlot6_0",654,355,14,9,38),
 ("114458_copsMasterPlay/u120_1",631,356,13,9,39),
 ("114942_copsMasterPlay/s6",645,353,13,9,38),
 ("114844_copsMasterPlay/a41",644,372,31,16,63),
 ("114844_copsMasterPlay/a59",644,377,31,16,63),
 ("114844_copsMasterPlay/a59",705,367,18,11,45),
 ("114844_copsMasterPlay/a59",772,367,18,11,45),
 ("114844_copsMasterPlay/a85",753,372,18,11,45),
 ("115804_copsMasterPlay/s6",660,348,14,9,39),
 ("115804_copsMasterPlay/waitSlot6_2",622,351,14,9,39),
 ("115541_copsMasterPlay/a23",802,385,26,15,51),
 ("115541_copsMasterPlay/a23",964,344,49,26,71),
 ("115541_copsMasterPlay/a5",654,390,21,13,44),
 ("120016_copsMasterPlay/s7",610,361,15,9,38),
 ("120016_copsMasterPlay/waitSlot7_2",609,367,14,9,37),
 ("120016_copsMasterPlay/waitSlot7_2",721,371,14,9,38),
 ("120132_copsMasterPlay/s12",638,352,18,11,45),
 ("120132_copsMasterPlay/s13",646,359,18,11,45),
 ("120132_copsMasterPlay/u141_0",573,358,18,11,45),
 ("120132_copsMasterPlay/u141_4",649,358,18,11,45),
 ("120339_copsMasterPlay/s1",656,370,34,17,68),
 ("120339_copsMasterPlay/u109_0",604,372,25,14,52),
 ("120339_copsMasterPlay/s3",641,355,21,12,51),
 ("120339_copsMasterPlay/waitSlot4_2",536,350,18,11,45),
 ("120339_copsMasterPlay/waitSlot4_2",660,352,18,11,45),
 ("120304_copsMasterPlay/a31",670,363,18,11,45),
 ("120304_copsMasterPlay/a3",496,359,14,9,38),
 ("120304_copsMasterPlay/a11",564,354,14,9,38),
 ("120304_copsMasterPlay/a11",607,359,14,9,38),
 ("120304_copsMasterPlay/a77",723,382,25,15,51),
 ("120304_copsMasterPlay/a71",597,389,21,13,44),
 ("120454_copsMasterPlay/waitSlot6_0",626,358,14,9,38),
 ("120454_copsMasterPlay/waitSlot6_1",615,360,14,9,38),
 ("120454_copsMasterPlay/waitSlot6_2",605,362,14,9,38),
 ("120454_copsMasterPlay/waitSlot6_2",537,361,14,9,38),
 ("121028_copsMasterPlay/waitSlot0_1",935,341,32,16,67),
 ("121102_copsMasterPlay/s3",660,357,21,13,49),
 ("121102_copsMasterPlay/waitSlot3_5",620,319,17,10,39),
 ("121102_copsMasterPlay/waitSlot3_5",743,321,17,10,39),
 ("121157_copsMasterPlay/u118_1",640,359,15,9,38),
 ("121157_copsMasterPlay/u118_3",534,360,15,9,38),
 ("121157_copsMasterPlay/u118_1",710,359,15,9,38),
 ("121157_copsMasterPlay/u118_1",753,361,15,9,38),
 ("121345_copsMasterPlay/check146",819,332,58,27,73),
 ("121345_copsMasterPlay/second146",640,366,25,15,51),
 ("121546_copsMasterPlay/slide14_3",632,360,18,11,45),
 ("121546_copsMasterPlay/slide14_7",622,361,18,11,45),
 ("122048_copsMasterPlay/s11",582,328,31,16,63),
 ("122048_copsMasterPlay/waitSlot11_2",580,332,31,16,63),
 ("122048_copsMasterPlay/s1",742,358,32,16,67),
 ("122754_copsMasterPlay/waitSlot3_3",743,328,18,10,40),
 ("122337_copsMasterPlay/s20",527,369,21,13,44),
 ("122337_copsMasterPlay/u146_1",471,369,21,13,44),
 ("122337_copsMasterPlay/s21",662,348,57,27,73),
 ("122337_copsMasterPlay/s1",605,369,32,16,67),
 ("122835_copsMasterPlay/slide19_1",650,363,21,12,43),
 ("122835_copsMasterPlay/slide19_5",659,361,21,12,43),
 ("122835_copsMasterPlay/slide19_9",647,361,21,12,43),
 ("122835_copsMasterPlay/s20",671,350,25,15,51),
 ("122835_copsMasterPlay/s20",849,316,51,26,70),
 ("123052_copsMasterPlay/s16",647,367,14,9,38),
 ("123052_copsMasterPlay/s18",656,366,14,9,38),
 ("123052_copsMasterPlay/s15",755,361,14,9,38),
 ("123052_copsMasterPlay/s15",643,354,14,9,38),
 ("123534_copsMasterPlay/u178_0",627,359,14,9,38),
 ("123534_copsMasterPlay/u178_1",642,360,14,9,38),
]
def decorate(g):
 return cv.subtract(g,cv.GaussianBlur(g,(0,0),3.1),dtype=cv.CV_32F)
@lru_cache(maxsize=32)
def cut(i):
 tag,x,y,w,t,b=stickers[i]
 return decorate(art(pic(tag))[y-t-9:y+b+9,x-w-9:x+w+9])[9:-9,9:-9]
def piece(g,i):
 return max(one(g,j,limited=i in (118,120,121,175,177,178)) for j in {108:(108,156,171,185,190),114:(114,115,83,86,159,173),116:(116,117,123,130,160,161,174,186),118:(118,119,129,149,150,162,170),139:(139,140,104,183,184),141:(141,142,143,105,152,153,154,155,181,182),120:(131,132,133,136,137,138,144,145,167,168,169),121:(121,127,128,151,164),146:(146,165,180,194),147:(147,179,189,195),175:(175,176,170,199),178:(196,197,200,201),148:(148,166,187,188,191,192,193),122:(122,83,86,134),109:(109,111,157),110:(110,112,113,98,99,124,158,172),98:(98,99),100:(100,90,107),101:(104,101),102:(105,106,102,103),87:(87,93,61),85:(85,97),95:(95,96),83:(83,86,67,94),80:(80,81),74:(74,78),75:(75,79,88,89),18:(18,25,27,50),19:(2,4,17,19,28,51),20:(20,6,9,29,38,65),21:(21,6,9,30,39,38,52,53),22:(22,26,31,32,44,57,71,72,73),58:(22,32,44,57,58,66),59:(61,59,67),60:(62,63,60,68),23:(33,20,21,41,45,56,69,70),24:(18,25,27,34,42,46),25:(18,25,27,35,40,43,47),36:(36,48,17,54),37:(12,16,37,49,55,64),0:(0,15),1:(1,3),2:(2,4,17),5:(5,7),6:(6,8,9,10),11:(11,13),12:(12,14,16)}.get(i,(i,)))
def one(g,i,limited=False):
 _,_,_,w,t,b=stickers[i]
 l,u,r,d=(510,262,770,496) if limited or i in (36,48,17,54,37,49,55,59,60,61,62,63,64,67,68) else (159,90,1121,585)
 area=decorate(g[u:d,l:r])
 _,q,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(area,cut(i),cv.TM_CCOEFF_NORMED))
 return round(q,3),x+l+w,y+u+t
