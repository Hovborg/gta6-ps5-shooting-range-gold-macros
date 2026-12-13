import unittest
from fruit import *

class MarketScreens(unittest.TestCase):
    def test_art(self):
        for n,want in [('r7a_0','gulerod'),('r8a_0','appelsin'),('r8b_4','broccoli'),('r3_0','gulerod'),('r2d','gulerod')]:
            a=archive(n)
            self.assertEqual(centered(a),want,n)
    def test_reject(self):
        for n in ('r9_0','r4_0','r6_1','r3_1','r8b_5','r7b_2','r3_end','r1a','market-foer','intermediate-foer','pause-aktiv','r7a_5','r8b_end'):
            self.assertIsNone(centered(archive(n)),n)
    def test_screen(self):
        self.assertTrue(menu(cv.imread(str(BASE/'marketNow3.png'),0)))
        self.assertFalse(menu(cv.imread(str(BASE/'marketNow2.png'),0)))
        self.assertFalse(menu(cv.imread(str(BASE/'030545_gold13/go.png'),0)))
        self.assertIsNone(market_ms(cv.imread(str(BASE/'030545_gold13/go.png'))))
        self.assertFalse(timeout(archive('r7b_2')))
        self.assertTrue(timeout(archive('r4_1')))
        for n in ('r9_0','r9_1','r4_1','r4_0','r6_1'):
            self.assertIsNone(market_ms(archive(n)),n)

if __name__=='__main__':unittest.main()
