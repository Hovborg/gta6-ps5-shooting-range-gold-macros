import unittest
from hunt_master import *

class Board(unittest.TestCase):
    def test_survey(self):
        for i,kinds in [(0,'L'),(4,'LS'),(20,'R'),(24,'RB'),(48,'LR'),(60,'RS'),(68,'B'),(76,'BS'),(100,'BR'),(124,'SR'),(144,'LB'),(164,'RS')]:
            g=art(pic('082644_huntMasterPlay/m'+str(i)))
            q,z,w=align(g)
            self.assertGreater(q,.84,i)
            seen={p[3] for p in candidates(quick(g),z,w)}
            self.assertEqual(set(kinds),seen,i)
    def test_no_icons(self):
        for i in [92,116,136,156]:
            g=art(pic('082644_huntMasterPlay/m'+str(i)))
            q,z,w=align(g)
            self.assertEqual(candidates(quick(g),z,w),[],i)
        for key in ['huntMasterPause','huntMasterRetry','huntMasterReady2','huntMasterMenu','063455_huntAdvPlay/view']:
            self.assertLess(align(art(pic(key)))[0],.84,key)
    def test_end(self):
        self.assertEqual(desired((1.,639,350,'B',24),0),(639,321))
        self.assertEqual(desired((1.,639,350,'B',24),2),(639,350))
        self.assertEqual(desired((1.,639,350,'R',8),0),(639,350))

if __name__=='__main__':unittest.main()
