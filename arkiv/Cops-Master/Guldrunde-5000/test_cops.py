import unittest
from cops import *

class Board(unittest.TestCase):
 def test_hud(self):
  self.assertEqual(chud(pic('100617_copsPlay/m25')).time_ms,55436)
  self.assertEqual(chud(pic('100617_copsPlay/end')).time_ms,54519)
  for n in ('copsFirstMenu','copsPause','copsRetry','roadCR18','huntMasterLeave1','100617_copsPlay/end'):
   self.assertFalse(allowed(pic(n)),n)
 def test_two_digit_board(self):
  for key in ('105534_copsIntPlay/win36','105534_copsIntPlay/win58','105534_copsIntPlay/waitSlot11_4','104809_copsIntPlay/from12'):
   self.assertTrue(allowed(pic(key)),key)
  for key in ('105534_copsIntPlay/end','copsIntRetry','copsIntPause'):
   self.assertFalse(allowed(pic(key)),key)
  img=pic('105534_copsIntPlay/waitSlot11_4').copy()
  img[477:502,1100:1210]=0
  self.assertFalse(allowed(img))
 def test_advanced_hud(self):
  for key in ('110551_copsAdvPlay/a10','110551_copsAdvPlay/a20','110551_copsAdvPlay/a56'):
   self.assertTrue(allowed(pic(key)),key)
  for key in ('110551_copsAdvPlay/end','copsAdvPause','110633_copsAdvPlay/a15'):
   self.assertFalse(allowed(pic(key)),key)
 def test_master_red_countdown(self):
  for key,ms,mult in [('121728',1311,3),('121345',1365,2)]:
   frame=pic(key+'_copsMasterPlay/second146')
   self.assertEqual(chud(frame),Hud(2700,mult,ms))
   self.assertTrue(allowed(frame))
   altered=frame.copy();altered[600:618,1194:1205]=28
   self.assertFalse(allowed(altered))
 def test_master_sunlight(self):
  for key in ('122621_copsMasterPlay/s1','122546_copsMasterPlay/u108_2'):
   self.assertTrue(allowed(pic(key)))
  for key in ('122621_copsMasterPlay/end','122621_copsMasterPlay/pause','122337_copsMasterPlay/ten10'):
   self.assertFalse(allowed(pic(key)))
  f=pic('122621_copsMasterPlay/s1').copy();f[679:704,1180:1261]=180
  self.assertFalse(allowed(f))
 def test_master_hud(self):
  self.assertEqual(chud(pic('112801_copsMasterPlay/a7')).time_ms,87546)
  self.assertTrue(allowed(pic('112801_copsMasterPlay/a16')))
  self.assertFalse(allowed(pic('copsMasterPause')))
 def test_all_art_files(self):
  for i,s in enumerate(stickers):
   self.assertTrue((BASE/(s[0]+'.png')).is_file(),s[0])
   self.assertEqual(cut(i).shape,(s[4]+s[5],s[3]*2))
 def test_placements(self):
  for key,i,x,y in [('101018_copsPlay/a4',0,568,289),('101056_copsPlay/b',0,715,346),('100921_copsPlay/a30',1,997,280),('100921_copsPlay/a66',2,870,264)]:
   a=pic(key)
   self.assertTrue(allowed(a),key)
   q,xx,yy=piece(art(a),i)
   self.assertGreater(q,.60,key)
   self.assertLessEqual(abs(xx-x)+abs(yy-y),5,key)
 def test_absence(self):
  for key in ('100617_copsPlay/m25','100921_copsPlay/a9','100749_copsPlay/a0'):
   for i in range(3):
    self.assertLess(piece(art(pic(key)),i)[0],.57,key)

if __name__=='__main__':unittest.main()
