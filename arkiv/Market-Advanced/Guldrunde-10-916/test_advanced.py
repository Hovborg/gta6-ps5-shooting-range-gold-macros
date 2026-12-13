import unittest
from advanced import *

class Proof(unittest.TestCase):
    def test_digits(self):
        for key,n in (('040653_adv/slot0_2',0),('040351_adv/slot6_1',6),('035145_adv/end',14)):
            self.assertTrue(correct_step(pic(key),n),key)
            self.assertFalse(correct_step(pic(key),n+1),key)
    def test_sun_and_shadow(self):
        names=['040202_adv/slot0_1','035608_adv/slot1_1','035608_adv/clear2','035608_adv/slot3_0','035608_adv/slot4_1','035714_adv/slot5_1','035714_adv/slot6_0','035714_adv/slot7_2','035714_adv/slot8_0','035714_adv/clear9','035714_adv/slot10_0','035714_adv/slot11_0','035755_adv/slot12_1','035755_adv/slot13_1','035839_adv/slot14_2']
        for n,key in enumerate(names):
            v,x,y=fruit_face(pic(key),n)
            self.assertGreater(v,.78,key)
            self.assertLessEqual(abs(x-640),12,key)
            self.assertLessEqual(abs(y-358),23,key)
        self.assertLess(fruit_face(pic('034623_adv/go'),0)[0],.73)
    def test_origin(self):
        for key,x,y in (('040104_adv/slot0_0',530,344),('035927_adv/slot0_2',643,362),('034724_adv/slot0_1',639,342)):
            u,v=origin(pic(key))
            self.assertAlmostEqual(u,x,delta=4)
            self.assertAlmostEqual(v,y,delta=4)
        for key in ('035238_adv/slot0_0','035316_adv/end','034623_adv/pause'):
            self.assertIsNone(origin(pic(key)))
    def test_right_edge(self):
        self.assertEqual(elapsed(pic('035714_adv/slot12_0')),12929)
        self.assertEqual(elapsed(pic('035714_adv/slot12_1')),13029)
        self.assertIsNone(elapsed(pic('035316_adv/end')))
    def test_running(self):
        self.assertEqual(display_ms(pic('035316_adv/end')),6428)
        self.assertEqual(display_ms(pic('resultAdv1')),24090)
        self.assertEqual(display_ms(pic('035145_adv/end')),19042)
        for q in ('../ranch/r9_0','035316_adv/pause','marketGold4','030545_gold13/go'):
            self.assertIsNone(display_ms(pic(q)))
        self.assertTrue(correct_step(pic('035608_adv/slot5_1'),5))
        self.assertFalse(correct_step(pic('035608_adv/slot5_1'),6))
        self.assertFalse(correct_step(pic('035316_adv/pause'),0))
    def test_enter_camera_only(self):
        self.assertEqual(opening_clock(pic('035316_adv/wait36')),1004)
        self.assertIsNone(elapsed(pic('035316_adv/wait36')))
        for q in ('../ranch/r9_0','035316_adv/pause','035316_adv/end','034807_adv/wait0','034623_adv/wait0'):
            self.assertIsNone(opening_clock(pic(q)))
    def test_ten(self):
        self.assertEqual(elapsed(pic('035145_adv/slot14_1')),18573)
        self.assertEqual(elapsed(pic('035145_adv/end')),19042)
        self.assertTrue(hud(pic('resultAdv1')))
        self.assertFalse(hud(pic('034623_adv/pause')))
        self.assertFalse(hud(pic('030545_gold13/go')) and elapsed(pic('030545_gold13/go')) is not None)
    def test_bright(self):
        self.assertEqual(elapsed(pic('034807_adv/wait0')),10742)
        self.assertEqual(elapsed(pic('034807_adv/end')),11444)
        self.assertEqual(elapsed(pic('034405_advpart/seen')),16134)
        self.assertEqual(icon(pic('034724_adv/after3'),7)[1:],(613,348))
        self.assertEqual(icon(pic('034724_adv/after3'),8)[1:],(727,361))
    def test_sprites(self):
        self.assertAlmostEqual(icon(pic('034623_adv/end'),0)[1],536,delta=2)
        self.assertAlmostEqual(icon(pic('034405_advpart/next'),5)[1],735,delta=3)
        self.assertAlmostEqual(icon(pic('034405_advpart/next'),6)[1],849,delta=3)
        for q in ('034020_avant/pause','034623_adv/go'):
            self.assertLess(icon(pic(q),0)[0],.73)
    def test_title(self):
        for q in ('av2ready','advancedStage2'):
            self.assertTrue(ready(pic(q)),q)
        for q in ('fruitReady1','marketGold4','032429_fruit/pause','032429_fruit/start','034020_avant/pause','030545_gold13/go'):
            self.assertFalse(ready(pic(q)),q)
    def test_shapes(self):
        a=pic('034020_avant/seen')
        self.assertGreater(icon(a,0)[0],.84)
        self.assertGreater(icon(pic('034020_avant/end'),0)[0],.70)
        for q in ('marketGold3','032429_fruit/pause','../ranch/r9_0','030545_gold13/go'):
            self.assertIsNone(elapsed(pic(q)),q)

if __name__=='__main__':unittest.main()
