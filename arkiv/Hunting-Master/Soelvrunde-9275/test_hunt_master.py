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
    def test_finale(self):
        for d,k,l,x,y in [('083124',123,'R',522,358),('083124',239,'B',751,352),('082959',203,'B',725,361),('082959',227,'B',730,336),('083124',267,'B',839,332),('083124',251,'B',769,355),('083430',175,'B',791,329),('083430',131,'B',696,376),('084253',59,'B',971,347),('084253',188,'B',637,372),('084026',179,'B',945,329),('084026',59,'B',940,346),('083806',171,'B',990,338)]:
            g=art(pic(d+'_huntMasterPlay/h'+str(k)))
            q,z,w=align(g)
            choices=extra_icons(g,z,w)
            self.assertTrue(any(label==l and abs(x-u)<6 and abs(y-v)<6 for _,u,v,label,j in choices),(k,choices))
        for i in [0,4,8,56,84,92,116,132,136,156]:
            g=art(pic('082644_huntMasterPlay/m'+str(i)))
            q,z,w=align(g)
            self.assertFalse(extra_icons(g,z,w),i)
    def test_master_round_markers(self):
        for d,k,x,y in [('084831','h21',654,399),('084831','delay5',655,403),('084831','h67',637,408),('084831','h203',654,367),('084831','h207',624,347),('084253','h188',637,372),('084026','h59',940,346),('084026','h179',945,329),('084026','h161',646,381)]:
            a=pic(d+'_huntMasterPlay/'+k)
            q,z,w=align(art(a))
            result=round_markers(a,z,w)
            self.assertTrue(any(label=='B' and abs(x-u)<5 and abs(y-v)<5 for _,u,v,label,j in result),(k,result))
            self.assertEqual(len(result),1,k)
        for i in [0,4,8,56,84,92,116,132,136,156]:
            a=pic('082644_huntMasterPlay/m'+str(i))
            q,z,w=align(art(a))
            self.assertFalse(round_markers(a,z,w),i)
    def test_bonus(self):
        big=(.91,645,373,'B',149)
        self.assertEqual(preference(big,0,50000,500,14), (645,334))
        self.assertEqual(preference(big,2,41900,900,8), (645,373))
        self.assertEqual(preference(big,0,30000,2000,1), (645,373))
        self.assertEqual(preference(big,2,50000,500,12), (645,334))
        self.assertEqual(preference(big,4,50000,500,10), (645,373))
        self.assertEqual(preference(big,2,5500,7000,2), (645,373))
    def test_early_group(self):
        big=(.91,645,373,'B',155)
        self.assertEqual(preference(big,2,33900,2700,15),(645,373))
        self.assertEqual(preference(big,2,24100,4800,12),(645,345))
        self.assertEqual(preference((.95,652,389,'B',156),0,3900,9510,11),(652,389))
    def test_wide_view(self):
        for s,z,w in [('h79',-236,21),('alignmentLost',-197,35)]:
            g=art(pic('091605_huntMasterPlay/'+s))
            q,x,y=align(g)
            self.assertGreater(q,.84)
            self.assertLess(abs(x-z)+abs(y-w),12)
    def test_same_stage(self):
        for d,k in [('092316','h29'), ('091948','h23')]:
            g=art(pic(d+'_huntMasterPlay/'+k))
            q,z,w=align(g)
            samples=stage_tiles(g,z,w)
            a=art(pic(d+'_huntMasterPlay/alignmentLost'))
            fit=match_tiles(a,samples)
            self.assertTrue(fit)
            self.assertLess(abs(fit[1]-z)+abs(fit[2]-w),111)
            for name in ['huntMasterPause','huntMasterRetry','huntMasterReady2','huntMasterMenu','063455_huntAdvPlay/view']:
                self.assertIsNone(match_tiles(art(pic(name)),samples),name)
    def test_focus_in_sun(self):
        g=art(pic('091948_huntMasterPlay/alignmentLost'))
        q,x,y=align(g)
        self.assertGreater(q,.84)
        self.assertLess(abs(x-340)+abs(y-5),10)
    def test_corner(self):
        for path in ['092512_huntMasterPlay/alignmentLost','092554_huntMasterPlay/view']:
            q,x,y=align(art(pic(path)))
            self.assertGreater(q,.84)
            self.assertLess(abs(x+157)+abs(y-21),14)
    def test_badge_variants(self):
        for d,k,j in [('090521',18,155),('090521',21,155),('090521',27,155),('090132',185,156)]:
            a=pic(d+'_huntMasterPlay/h'+str(k))
            q,z,w=align(art(a))
            self.assertEqual([x[-1] for x in round_markers(a,z,w)],[j],k)
    def test_icon_agreement(self):
        for d,k,x,y,label in [('085858',11,631,346,'R'),('085858',35,647,393,'B'),('085741',47,644,366,'S'),('085741',127,649,354,'R')]:
            a=pic(d+'_huntMasterPlay/h'+str(k))
            g=art(a)
            q,z,w=align(g)
            options=candidates(confirmed(quick(g),z,w),z,w)+round_markers(a,z,w)
            self.assertTrue(any(l==label and abs(x-u)<5 and abs(y-v)<6 for _,u,v,l,j in options),(d,k,options))
        for i in [92,116,136,156]:
            g=art(pic('082644_huntMasterPlay/m'+str(i)))
            q,z,w=align(g)
            self.assertEqual(candidates(confirmed(quick(g),z,w),z,w),[])
    def test_playfield_dusk(self):
        for path,x,y in [('085607_huntMasterPlay/h3',177,-19),('085607_huntMasterPlay/h11',-55,32),('085607_huntMasterPlay/alignmentLost',357,-2)]:
            q,z,w=align(art(pic(path)))
            self.assertGreater(q,.84)
            self.assertLess(abs(z-x)+abs(w-y),16)
    def test_focus_ui(self):
        self.assertEqual(focus_ui(49700,8,650,'L',317,8),1)
        self.assertEqual(focus_ui(49100,7,450,'B',625,10),0)
        self.assertEqual(focus_ui(35200,14,2050,'R',819,3),2)
        self.assertEqual(focus_ui(35400,14,2050,'R',819,0),0)
        self.assertEqual(focus_ui(9800,29,7700,'S',713,5),3)
    def test_credits(self):
        self.assertTrue(intermission(16,1,38200,2500,0))
        self.assertFalse(intermission(16,1,38200,2500,1))
        self.assertFalse(intermission(12,5,41400,1250,0))
        self.assertTrue(intermission(29,4,16200,6850,1))
        self.assertFalse(intermission(31,2,12200,8550,2))
        big=(.91,645,373,'B',155)
        self.assertEqual(preference(big,2,35200,2700,15),(645,373))
        self.assertEqual(preference(big,4,35200,2900,13),(645,373))
    def test_end(self):
        self.assertEqual(desired((1.,639,350,'B',24),0),(639,321))
        self.assertEqual(desired((1.,639,350,'B',24),2),(639,350))
        self.assertEqual(desired((1.,639,350,'R',8),0),(639,350))

if __name__=='__main__':unittest.main()
