import unittest
from hunt import *

class Proof(unittest.TestCase):
    def test_art(self):
        for key,idx,x,y in [('050300_huntPlay/view',0,642,357),
                            ('050237_huntPlay/view',1,753,356),
                            ('050227_huntPlay/adj',0,638,361)]:
            a=pic(key)
            self.assertTrue(hunting(a))
            v,u,w=locate(art(a),idx)
            self.assertGreater(v,.83)
            self.assertLessEqual(abs(x-u)+abs(y-w),3)

    def test_screen(self):
        for key in ['huntPause','huntRetry','huntDoor7','044744_master/slot0_0','000905_round100/20c']:
            self.assertFalse(hunting(pic(key)),key)

    def test_hunt_round(self):
        for key,x in [('050300_huntPlay/view',0),('050511_huntPlay/a0_2',1),('050511_huntPlay/s4',412)]:
            g=art(pic(key))
            conf,dx,dy=max(stand(g))
            self.assertGreater(conf,.79)
            self.assertLessEqual(abs(x-dx),3)

    def test_far_cartoon(self):
        for key in ['051251_huntPlay/h55','051251_huntPlay/h67']:
            g=art(pic(key))
            conf,x,y,i=max((*locate(g,i),i) for i in range(len(pattern)))
            self.assertGreater(conf,.835)
            self.assertEqual(i,8)

    def test_no_sprites(self):
        for key in ['050300_huntPlay/s2','050328_huntPlay/b12','huntPause','huntRetry','050328_huntPlay/b69']:
            self.assertLess(max(locate(art(pic(key)),i)[0] for i in range(len(pattern))),.805,key)

if __name__=='__main__':unittest.main()
