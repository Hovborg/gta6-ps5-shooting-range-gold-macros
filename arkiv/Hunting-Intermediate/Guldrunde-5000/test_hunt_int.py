import unittest
from hunt_int import *

class Proof(unittest.TestCase):
    def test_quick(self):
        for key in ['053133_huntIntPlay/h110','052025_huntIntPlay/h46','053242_huntIntPlay/h31','053336_huntIntPlay/h58','052025_huntIntPlay/h0','052415_huntIntPlay/h0']:
            g=art(pic(key))
            found=quick(g)
            for v,x,y,i in icons_in(g):
                if v<.851:continue
                self.assertTrue(any(w>=.81 and max(abs(x-l),abs(y-t))<=4 for w,l,t,j in found),(key,i,x,y))
    def test_small(self):
        for key,x,y in [('h243',781,320),('h247',686,348),('h167',609,360)]:
            a=pic('054030_huntIntPlay/'+key)
            self.assertTrue(any(v>.815 and abs(l-x)<8 and abs(t-y)<9 for v,l,t,i in quick(art(a),tinted(a))),key)
    def test_day(self):
        for key,x,y in [('h87',694,331),('h51',644,334),('h51',688,360),('h163',658,342),('h303',671,391)]:
            a=pic('054753_huntIntPlay/'+key)
            self.assertTrue(any(v>.815 and abs(l-x)<8 and abs(t-y)<9 for v,l,t,i in quick(art(a))),key)
            self.assertGreater(max(board(art(a)))[0],.815,key)
        for key in ['054724_huntIntPlay/view','054427_huntIntPlay/view','054403_huntIntPlay/view']:
            self.assertLess(max(board(art(pic(key))))[0],.787,key)
    def test_sunrise(self):
        for key,x in [('h7',677),('h147',650),('h171',875),('h215',694),('h227',620),('h287',759),('h323',824)]:
            a=pic('055023_huntIntPlay/'+key)
            self.assertTrue(any(v>.815 and abs(l-x)<8 for v,l,t,i in quick(art(a))),key)
        for key in ['h39','h63']:
            self.assertLess(max(quick(art(pic('055023_huntIntPlay/'+key))))[0],.81,key)
    def test_long_view(self):
        for key in ['h131','h143','h199','h295']:
            self.assertGreater(max(board(art(pic('055344_huntIntPlay/'+key))))[0],.82,key)
        for key in ['h64','h67']:
            a=pic('055344_huntIntPlay/'+key)
            self.assertTrue(any(v>.815 and i in (3,7,24,36,52,54,55) for v,l,t,i in quick(art(a))),key)
        self.assertLess(max(board(art(pic('055311_huntIntPlay/view'))))[0],.787)
    def test_distant(self):
        for key,x in [('h119',628),('h167',685),('h77',543),('h215',581),('h219',658),('h219',752)]:
            a=pic('055624_huntIntPlay/'+key)
            self.assertTrue(any(v>.815 and abs(l-x)<8 for v,l,t,i in quick(art(a))),key)
    def test_center(self):
        for key,x in [('h119',642),('h159',659),('h103',676),('h83',642)]:
            a=pic('055840_huntIntPlay/'+key)
            self.assertTrue(any(v>.815 and abs(l-x)<8 for v,l,t,i in quick(art(a))),key)
            self.assertGreater(max(board(art(a)))[0],.82,key)
    def test_wide(self):
        for key,x in [('h84',775),('h94',721),('h143',694)]:
            a=pic('060524_huntIntPlay/'+key)
            self.assertTrue(any(v>.815 and abs(l-x)<8 for v,l,t,i in quick(art(a))),key)
    def test_slow(self):
        for key,x in [('053000_huntIntPlay/focus',827),('052926_huntIntPlay/focus5',641)]:
            a=pic(key)
            self.assertTrue(tinted(a))
            c=[(v,l,t) for v,l,t,i in icons_in(art(a),True) if i in (19,22,23)]
            self.assertTrue(any(v>.82 and abs(l-x)<9 for v,l,t in c))
        self.assertFalse(tinted(pic('053000_huntIntPlay/view')))
    def test_two_same_icons(self):
        for key,x in [('h21',626),('h46',644),('h95',736)]:
            a=pic('052025_huntIntPlay/'+key)
            opts=icons_in(art(a))
            self.assertTrue(any(v>.815 and abs(l-x)<8 for v,l,t,i in opts),key)
    def test_clusters(self):
        for key,x,y in [('h3',678,346),('h43',757,319),('h75',745,348),('h91',808,374)]:
            a=pic('051759_huntIntPlay/'+key)
            opts=icons_in(art(a))
            self.assertTrue(any(v>.815 and abs(l-x)<8 and abs(t-y)<9 for v,l,t,i in opts),key)
    def test_no_icons(self):
        for key in ['huntIntPause','huntIntRetry','051759_huntIntPlay/h31','051759_huntIntPlay/h83','044744_master/slot0_0']:
            self.assertLess(max(icons_in(art(pic(key))))[0],.805,key)

if __name__=='__main__':unittest.main()
