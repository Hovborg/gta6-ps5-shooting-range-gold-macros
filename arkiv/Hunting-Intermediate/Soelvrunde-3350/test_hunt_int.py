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
