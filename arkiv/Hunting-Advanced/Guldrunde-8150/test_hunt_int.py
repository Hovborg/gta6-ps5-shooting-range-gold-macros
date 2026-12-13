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
    def test_advanced(self):
        for key in ['061218_huntAdvPlay/view']:
            g=board_frame(art(pic(key)),.78)
            self.assertGreater(max(board(g))[0],.85)
            self.assertTrue(any(v>.815 and abs(l-665)<7 for v,l,t,i in quick(g)))
        for key,x in [('h64',822),('h68',806)]:
            g=board_frame(art(pic('061319_huntAdvPlay/'+key)),.78)
            self.assertTrue(any(v>.815 and abs(l-x)<5 for v,l,t,i in quick(g)),key)
        self.assertLess(max(board(board_frame(art(pic('055311_huntIntPlay/view')),.78)))[0],.8)
    def test_frozen_clock(self):
        live=BoardClock()
        self.assertTrue(live.fresh(41629,0))
        self.assertFalse(live.fresh(41629,130))
        self.assertTrue(live.fresh(41608,220))
        self.assertFalse(live.fresh(41608,530))
        with self.assertRaises(FrozenBoard):live.fresh(41608,920)
        with self.assertRaises(FrozenBoard):live.fresh(41500,1010)
        live=BoardClock()
        self.assertTrue(live.fresh(53250,0))
        self.assertFalse(live.fresh(53250,101))
        self.assertTrue(live.fresh(53217,110))
    def test_small_input(self):
        from unittest.mock import patch,Mock
        for delta in [(8,0),(-7,1),(3,-7),(0,8)]:
            p,c=Mock(),Mock()
            with patch('hunt_int.sleep'),patch('hunt.sleep'):
                zoom_tick(p,c,*delta)
            sent=p.stick.call_args_list[0].args[1:]
            self.assertGreater(np.dot(sent,delta),0,delta)
    def test_moving_cartoon(self):
        self.assertAlmostEqual(cartoon_drift((38,672,52000),38,684,51600),30)
        self.assertAlmostEqual(cartoon_drift((38,672,52000),38,660,51600),-30)
        self.assertEqual(cartoon_drift((38,672,52000),38,674,51600),0)
        self.assertEqual(cartoon_drift((38,672,52000),37,684,51600),0)
        self.assertEqual(cartoon_drift((38,672,52000),38,723,51600),0)
        self.assertEqual(cartoon_drift(None,38,684,51600),0)
    def test_advanced_groups(self):
        for key,x in [('h43',649),('h106',623),('h111',639),('h115',630),('h169',647),('h177',645)]:
            a=pic('062550_huntAdvPlay/'+key)
            g=board_frame(art(a),.78)
            self.assertTrue(any(v>.815 and abs(l-x)<5 for v,l,t,i in quick(g)),key)
    def test_live_retry(self):
        self.assertTrue(trailing(51769,175,1))
        self.assertTrue(trailing(36830,1200,1))
        self.assertTrue(trailing(17990,2325,3))
        self.assertFalse(trailing(51769,300,1))
        self.assertFalse(trailing(41900,1500,3))
        self.assertFalse(trailing(19776,3500,4))
        self.assertFalse(trailing(1250,6325,5))
    def test_advanced_interval(self):
        self.assertTrue(busy_after_gap(4,4,0))
        self.assertTrue(busy_after_gap(4,4,1300))
        self.assertTrue(busy_after_gap(4,None,1550))
        self.assertFalse(busy_after_gap(4,17,1950))
        self.assertFalse(busy_after_gap(4,4,2900))
    def test_moving_group(self):
        self.assertAlmostEqual(cartoon_drift((1,637,30500),1,641,30375),32)
        self.assertEqual(cartoon_drift((1,637,30500),1,638,30375),0)
        self.assertTrue(crossing_soon(9,-30,3))
        self.assertFalse(crossing_soon(9,30,3))
        self.assertFalse(crossing_soon(-30,32,1))
        self.assertFalse(crossing_soon(-9,33,23))
    def test_focus_interval(self):
        self.assertEqual(focus_part(49500,4,400,0,False,106),0)
        self.assertEqual(focus_part(49500,4,400,0,True,106),3)
        self.assertEqual(focus_part(38900,9,1300,0,True,106),0)
        self.assertEqual(focus_part(38900,10,1500,0,False,106),5)
        self.assertEqual(focus_part(28400,15,3000,245,True,106),0)
        self.assertEqual(focus_part(28400,15,3000,156,False,96),0)
        self.assertEqual(focus_part(28400,15,3000,134,False,106),7)
        self.assertEqual(focus_part(8400,20,5000,135,True,106),11)
    def test_disappearing(self):
        self.assertTrue(just_scored((1,638,318,29786),1,637,316,29576))
        self.assertTrue(just_scored((3,542,339,39173),3,550,336,38963))
        self.assertFalse(just_scored((1,638,318,29786),3,637,316,29576))
        self.assertFalse(just_scored((1,541,309,49123),1,513,312,48766))
        self.assertFalse(just_scored((1,541,309,49123),1,541,312,46999))
    def test_late_light(self):
        for key,x in [('h98',625),('h111',599),('h131',524),('h193',630)]:
            a=pic('070249_huntAdvPlay/'+key)
            g=board_frame(art(a),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<6 for v,l,t,i in quick(g,False,True)),key)
            self.assertGreater(max(sunny_board(g))[0],.89,key)
        for key in ('063455_huntAdvPlay/view','055311_huntIntPlay/view'):
            self.assertLess(max(sunny_board(board_frame(art(pic(key)),.78)))[0],.80)
    def test_stay_with_one(self):
        self.assertTrue(same_artwork((1,631,7558),1,633,7157))
        self.assertFalse(same_artwork((1,631,7558),1,576,7157))
        self.assertFalse(same_artwork((1,631,7558),3,631,7157))
        self.assertFalse(same_artwork(None,1,631,7157))
        self.assertGreaterEqual(moving_step(9,31),27)
        self.assertLessEqual(moving_step(-8,-30),-26)
        self.assertEqual(moving_step(11,0),11)
    def test_glare(self):
        for key,x in [('071643_huntAdvPlay/view',342),('071557_huntAdvPlay/h119',342),('071225_huntAdvPlay/h114',305)]:
            g=board_frame(art(pic(key)),.78)
            q,z,w=max(sunny_board(g))
            self.assertGreater(q,.89,key)
            self.assertLess(abs(z-x),9,key)
        self.assertEqual(waiting_position(16,31500,82,15),(270,-19))
    def test_shadow(self):
        for key,x in [('071837_huntAdvPlay/h19',665),('071837_huntAdvPlay/h39',596),('071905_huntAdvPlay/h23',660)]:
            a=pic(key)
            g=board_frame(art(a),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<8 for v,l,t,i in quick(g,False,True)),key)
        a=pic('071905_huntAdvPlay/h71')
        self.assertGreater(max(sunny_board(board_frame(art(a),.78)))[0],.89)
    def test_shadow_full(self):
        for key,x in [('h19',660),('h23',660),('h27',641)]:
            g=board_frame(art(pic('072047_huntAdvPlay/'+key)),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<5 for v,l,t,i in quick(g,False,True)),key)
        self.assertEqual(waiting_position(2,55500,35,15),(94,16))
    def test_noon(self):
        for key,x in [('h15',96),('h7',-80)]:
            g=board_frame(art(pic('072406_huntAdvPlay/'+key)),.78)
            q,z,w=max(sunny_board(g))
            self.assertGreater(q,.89,key)
            self.assertLess(abs(z-x),6,key)
    def test_evening(self):
        for key,x in [('h19',631),('h71',645),('h71',873),('h83',635)]:
            g=board_frame(art(pic('072832_huntAdvPlay/'+key)),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<5 for v,l,t,i in quick(g,False,True)),key)
        for key,x in [('h175',655),('h187',725)]:
            g=board_frame(art(pic('072711_huntAdvPlay/'+key)),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<5 for v,l,t,i in quick(g,False,True)),key)
    def test_late_focus_board(self):
        for key,x,y in [('h79',87,33),('h87',118,33),('h71',-98,28)]:
            g=board_frame(art(pic('073633_huntAdvPlay/'+key)),.78)
            point=matching_logs(g)
            self.assertIsNotNone(point,key)
            self.assertLess(max(abs(point[0]-x),abs(point[1]-y)),5,key)
    def test_tinted_board(self):
        for d,k,x in [('074715',71,-110),('074554',75,-101),('074815',139,290)]:
            g=board_frame(art(pic(d+'_huntAdvPlay/h'+str(k))),.78)
            q,z,w=max(sunny_board(g))
            self.assertGreater(q,.92)
            self.assertLess(abs(z-x),6)
    def test_log_patterns(self):
        for key,x,y in [('073029_huntAdvPlay/h19',126,14),('073029_huntAdvPlay/h7',-79,13),
            ('072952_huntAdvPlay/h83',-96,16),('061319_huntAdvPlay/h68',109,27),('072639_huntAdvPlay/h55',49,50)]:
            g=board_frame(art(pic(key)),.78)
            z,w=matching_logs(g)
            self.assertLess(max(abs(z-x),abs(w-y)),4,key)
            self.assertGreater(max(sunny_board(g))[0],.83,key)
        for key in ('063455_huntAdvPlay/view','055311_huntIntPlay/view','huntAdvPause','huntAdvResultOne','044744_master/slot0_0'):
            g=board_frame(art(pic(key)),.78)
            self.assertIsNone(matching_logs(g),key)
    def test_shady_bear(self):
        for key,x in [('h75',650),('h83',608)]:
            g=board_frame(art(pic('072952_huntAdvPlay/'+key)),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<5 for v,l,t,i in quick(g,False,True)),key)
    def test_glowing_cartoon(self):
        for key,x in [('h62',650),('h67',615),('h71',603)]:
            g=board_frame(art(pic('073347_huntAdvPlay/'+key)),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<5 and i>=129 for v,l,t,i in quick(g,False,True)),key)
        self.assertEqual(extra_points(7,45200,0,700,315),(0,27,9))
        self.assertEqual(extra_points(10,43400,3,700,315),(0,0,7))
        self.assertEqual(extra_points(9,41842,2,700,315),(0,0,7))
        self.assertEqual(extra_points(7,38000,0,700,315),(0,0,8))
    def test_overlay(self):
        for d,k,x in [('073948',27,645),('073347',23,648),('073823',27,658),('073948',31,658)]:
            g=board_frame(art(pic(d+'_huntAdvPlay/h'+str(k))),.78)
            q,z,w=max(sunny_board(g))
            h=overlap_piece(g,z,w,3,52000)
            self.assertTrue(h and abs(h[0][1]-21-x)<5,(d,k,h))
        for k,x in [(63,634),(64,675),(65,675)]:
            g=board_frame(art(pic('074018_huntAdvPlay/h'+str(k))),.78)
            q,z,w=max(sunny_board(g))
            h=overlap_piece(g,z,w,8,42500)
            self.assertTrue(h and abs(h[0][1]-x)<5,(k,h))
        for d,k in [('073948',19),('073948',23),('074018',59),('074018',75)]:
            g=board_frame(art(pic(d+'_huntAdvPlay/h'+str(k))),.78)
            q,z,w=max(sunny_board(g))
            self.assertFalse(overlap_piece(g,z,w,3,52000),(d,k))
            self.assertFalse(overlap_piece(g,z,w,8,42500),(d,k))
    def test_sequence_after_bonus(self):
        self.assertEqual(prepared(12,2,39500,25,11),(-106,44))
        self.assertEqual(prepared(10,0,39500,25,11),(-106,44))
        self.assertEqual(prepared(15,2,34900,25,11),(6,46))
        self.assertEqual(prepared(17,2,31200,25,11),(293,-29))
        self.assertEqual(prepared(4,0,49500,25,11),(97,49))
    def test_night_group(self):
        for k,x in [(63,637),(67,617),(70,636)]:
            g=board_frame(art(pic('080303_huntAdvPlay/h'+str(k))),.78)
            q,z,w=max(sunny_board(g))
            h=overlap_piece(g,z,w,8,42500)
            self.assertTrue(h and abs(h[0][1]-x)<6,(k,h))
    def test_separate_rewards(self):
        self.assertFalse(duplicate((1,514,315,49530),1,528,303,48717,5))
        self.assertTrue(duplicate((1,514,315,49530),1,515,314,49386,5))
        self.assertTrue(duplicate((1,514,315,49530),1,515,314,49000,5))
        self.assertTrue(enough_for_gold(7950,5,823,29,655,374,.918))
        self.assertFalse(enough_for_gold(7725,5,823,29,655,374,.918))
        self.assertFalse(enough_for_gold(7950,5,823,29,687,375,.931))
        self.assertFalse(enough_for_gold(7950,5,823,29,655,374,.625))
    def test_overlap_transition(self):
        self.assertEqual(across_seven(290,-32,233,-81,28,29058), (301,-116))
        self.assertEqual(across_seven(289,-18,254,-64,28,27752), (322,-99))
        self.assertEqual(across_seven(111,19,254,-64,28,27752), (254,-64))
        self.assertEqual(across_seven(289,-18,254,-64,28,19333), (254,-64))
    def test_group_poses(self):
        for seen,t,result in [(4,49120,(97,49)),(7,45000,(-60,45)),(10,39800,(83,31)),(15,29510,(238,3))]:
            self.assertEqual(waiting_position(seen,t,0,15),result)
        self.assertEqual(waiting_position(8,43700,16,19),(16,19))
    def test_sun(self):
        for key,x in [('065309_huntAdvPlay/h59',721),('065309_huntAdvPlay/h51',664),('065211_huntAdvPlay/h27',686)]:
            a=pic(key)
            g=board_frame(art(a),.78)
            self.assertTrue(any(v>=.83 and abs(l-x)<5 for v,l,t,i in quick(g,False,True)),key)
    def test_group_four(self):
        for key in ('064609_huntAdvPlay/h60','064609_huntAdvPlay/h64','064609_huntAdvPlay/h72','064526_huntAdvPlay/h68','064526_huntAdvPlay/h76'):
            a=pic(key)
            g=board_frame(art(a),.78)
            q,z,w=max(board(g))
            self.assertTrue(any(v>=.83 and abs(x-z-700)<=9 and abs(y-w-315)<=7 for v,x,y,j in quick(g,False,True)),key)
    def test_left_corner(self):
        for key in ('063203_huntAdvPlay/h111','062908_huntAdvPlay/h104'):
            a=pic(key)
            g=board_frame(art(a),.78)
            q,z,w=max(board(g))
            self.assertTrue(any(v>=.81 and abs(x-z-400)<=12 and abs(y-w-402)<=8 for v,x,y,j in quick(g,False,True)),key)
    def test_advanced_fast(self):
        for key in ('h1','h4','h16','h25','h38','h69','h72','h75','h79','h185','h191'):
            a=pic('062908_huntAdvPlay/'+key)
            g=board_frame(art(a),.78)
            self.assertGreaterEqual(max(quick(g,tinted(a),advanced=True))[0],.805,key)
        g=board_frame(art(pic('063455_huntAdvPlay/view')),.78)
        self.assertLess(max(board(g))[0],.81)
    def test_late(self):
        for key,x in [('h75',652),('h79',660),('h185',698),('h191',615)]:
            a=pic('062908_huntAdvPlay/'+key)
            g=board_frame(art(a),.78)
            self.assertTrue(any(v>.815 and abs(l-x)<5 for v,l,t,i in quick(g)),key)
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
