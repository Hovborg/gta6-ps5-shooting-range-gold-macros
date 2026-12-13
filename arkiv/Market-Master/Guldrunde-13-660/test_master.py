import unittest
from master import *

class Proof(unittest.TestCase):
    def test_dusk(self):
        v,x,y=find_fruit(pic('044318_master/slot15_1'),15)
        self.assertGreater(v,.82)
        self.assertLessEqual(abs(632-x)+abs(363-y),3)
    def test_final_stretch(self):
        self.assertTrue(step_ok(pic('043102_master/slot16_3'),16))
        self.assertFalse(step_ok(pic('043102_master/slot15_2'),16))
        self.assertEqual(clock(pic('masterStateNow'),False),26941)
        self.assertEqual(clock(pic('042753_master/slot10_3')),11961)
        self.assertEqual(clock(pic('042156_master/slot0_0')),542)
    def test_title(self):
        self.assertTrue(master_menu(pic('masterRestart'),True))
        self.assertTrue(master_menu(pic('041932_masterLook/pause'),False))
        for q in ('041606_adv/end','034623_adv/pause','advancedStage2','fruitReady1','masterChoice'):
            self.assertFalse(any(master_menu(pic(q),selected) for selected in (False,True)),q)
    def test_play(self):
        a=pic('041932_masterLook/seen')
        self.assertEqual(clock(a),4854)
        self.assertEqual(clock(pic('041902_masterIntro/g13'),False),2539)
        self.assertEqual(clock(pic('041932_masterLook/again')),5292)
        self.assertGreater(find_fruit(a,0)[0],.83)
        for q in ('041606_adv/end','041606_adv/slot0_0','035316_adv/end','../ranch/r9_0','034623_adv/go','masterRestart'):
            self.assertIsNone(clock(pic(q),False),q)

if __name__=='__main__':unittest.main()
