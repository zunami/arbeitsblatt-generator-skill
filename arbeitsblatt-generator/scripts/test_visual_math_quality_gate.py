#!/usr/bin/env python3
import itertools
import unittest
from fractions import Fraction as F
from visual_math_quality_gate import *
from druckprofile import choose_profile, CATEGORIES, category


class MathVisualTests(unittest.TestCase):
    def test_area_perimeter(self):
        self.assertEqual(area_perimeter([[0,0],[1,0],[0,1]],2),{'area':12,'perimeter':16})
    def test_hole_perimeter(self):
        cells=[[x,y] for x,y in itertools.product(range(3),repeat=2) if (x,y)!=(1,1)]
        self.assertEqual(area_perimeter(cells),{'area':8,'perimeter':16})
    def test_duplicate_cell(self):
        with self.assertRaises(ValueError): area_perimeter([[0,0],[0,0]])
    def test_mosaic(self):
        self.assertEqual(mosaic_fractions([['red','blue'],['red','yellow']],['red','blue','yellow','green']),
                         {'red':F(1,2),'blue':F(1,4),'yellow':F(1,4),'green':F(0)})
    def test_mosaic_invalid(self):
        for m,cat in [([['a','b'],['a']],None),([['a','b']],['a']),([['a']],['a','a'])]:
            with self.assertRaises(ValueError): mosaic_fractions(m,cat)
    def test_wheel(self):
        self.assertEqual(wheel_probability(['r','b','r','g'],['r']),F(1,2))
        self.assertEqual(wheel_probability(['r','b'],['r'],['1/4','3/4']),F(1,4))
        self.assertEqual(wheel_probability(['r'],['r']),F(1))
        self.assertEqual(wheel_probability(['r'],['g']),F(0))
    def test_wheel_ties(self):
        self.assertEqual(wheel_ranking({'C':['r','b'],'B':['b','r'],'A':['b','b']},['r'])['ascending'],[['A'],['B','C']])
    def test_wheel_invalid(self):
        with self.assertRaises(ValueError): wheel_probability(['r','b'],['r'],[0,1])
    def test_numberline(self):
        self.assertEqual(numberline_position(725,700,800,80),20)
        with self.assertRaises(ValueError): numberline_position(801,700,800,80)
    def test_transform(self):
        self.assertEqual(transform([[2,4],[4,2]],'1/2'),[(1,2),(2,1)])
        self.assertEqual(transform([[1,2]],mirror={'axis':'x','at':3}),[(5,2)])
        with self.assertRaises(ValueError): transform([[1,2]],0)
    def test_lines(self):
        self.assertEqual(line_relation([0,0],[1,2],[4,4],[2,5]),{'parallel':False,'perpendicular':True})
        self.assertTrue(line_relation([0,0],[1,2],[3,4],[4,6])['parallel'])
        with self.assertRaises(ValueError): line_relation([0,0],[0,0],[0,0],[1,0])
    def test_units(self):
        for v,a,b,expected in [(2,'m²','cm2',20000),('3/4','kg','g',750),(1,'kg','dag',100),
                                (1,'t','kg',1000),('1/8','l','ml',125),('1/4','h','min',15),
                                (1,'year','month',12),('2.65','EUR','c',265)]:
            self.assertEqual(convert(v,a,b),expected)
    def test_invalid_units(self):
        for a,b in [('m','m2'),('month','d'),('kg','ml')]:
            with self.assertRaises(ValueError): convert(1,a,b)
    def test_clock(self):
        self.assertEqual(clock_angles('07:45'),{'hour':F(465,2),'minute':270})
        self.assertEqual(clock_angles('00:00'),{'hour':0,'minute':0})
        self.assertEqual(duration('23:40','00:15',True),35)
        with self.assertRaises(ValueError): duration('23:40','00:15')
        with self.assertRaises(ValueError): clock_angles('12:60')
    def test_intervals(self):
        intervals=[{'key':'red','min':0,'max':99},{'key':'blue','min':100,'max':199}]
        self.assertEqual(interval_classes([['+',90,9],['*',25,4]],intervals),
                         [{'value':99,'category':'red'},{'value':100,'category':'blue'}])
        with self.assertRaises(ValueError): interval_classes([200],intervals)
        with self.assertRaises(ValueError): interval_classes([[':',1,2]],intervals)
        intervals[1]['min']=99
        with self.assertRaises(ValueError): interval_classes([99],intervals)
        intervals[1]['min']=101
        with self.assertRaises(ValueError): interval_classes([98],intervals)
    def test_pairs(self):
        self.assertEqual(pair_matches([1,2,3],[3,1,2]),[[1,2,0]])
        self.assertEqual(pair_matches([1,1],[1,1],False),[[0,1],[1,0]])
        with self.assertRaises(ValueError): pair_matches([1,1],[1,1])
        with self.assertRaises(ValueError): pair_matches([1,2],[3,1])
    def test_chart(self):
        result=chart_data(['A','B'],[3,7],10,2)
        self.assertEqual(result['total'],10); self.assertEqual(result['relative_heights'],[F(3,10),F(7,10)])
        with self.assertRaises(ValueError): chart_data(['A'],[12],10,2)
        with self.assertRaises(ValueError): chart_data(['A'],[2],10,3)
    def test_coins(self):
        result=coin_combinations(65,[50,20,10,5],4)
        brute=[list(p) for p in itertools.product(range(5),repeat=4) if sum(p)<=4 and sum(a*b for a,b in zip(p,[50,20,10,5]))==65]
        self.assertEqual(result,brute)
    def test_tree(self):
        self.assertEqual(len(combinations([['a','b'],['c','d'],['e','f','g']])),12)
    def test_cube_projection(self):
        r=cube_projections([[0,0,0],[0,0,1],[1,0,0],[0,1,0]])
        self.assertEqual(r['front'],[(0,0),(0,1),(1,0)])
        self.assertEqual(r['heights'],[[0,0,2],[0,1,1],[1,0,1]])
        with self.assertRaises(ValueError): cube_projections([[0,0,1]])
    def test_cube_net(self):
        r=cube_net([[0,0],[1,0],[2,0],[3,0],[1,1],[1,-1]])
        self.assertTrue(r['valid']); self.assertEqual(len(r['opposite']),3)
        self.assertFalse(cube_net([[i,0] for i in range(6)])['valid'])
        self.assertFalse(cube_net([[x,y] for x in range(3) for y in range(2)])['valid'])
    def test_all_free_hexominoes(self):
        # Independent combinatorial enumeration: 35 free hexominoes, 11 cube nets.
        def canonical(cells):
            versions=[]
            for swap in (False,True):
                for sx,sy in itertools.product((-1,1),repeat=2):
                    pts=[(sx*(y if swap else x),sy*(x if swap else y)) for x,y in cells]
                    lx=min(x for x,y in pts); ly=min(y for x,y in pts)
                    versions.append(tuple(sorted((x-lx,y-ly) for x,y in pts)))
            return min(versions)
        shapes={((0,0),)}
        for size in range(2,7):
            next_shapes=set()
            for shape in shapes:
                s=set(shape)
                for x,y in s:
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        if (x+dx,y+dy) not in s: next_shapes.add(canonical(s|{(x+dx,y+dy)}))
            shapes=next_shapes
        self.assertEqual(len(shapes),35)
        self.assertEqual(sum(cube_net(s)['valid'] for s in shapes),11)
    def test_cli_shape(self):
        task={'id':'A','type':'numberline_position','params':{'value':25,'minimum':0,'maximum':50,'width':100},'expected':50}
        self.assertTrue(check(task)['ok']); task['expected']=51; self.assertFalse(check(task)['ok'])
        task['type']='unknown'
        with self.assertRaises(ValueError): check(task)
    def test_exact_input(self):
        with self.assertRaises(ValueError): q(0.1)
        with self.assertRaises(ValueError): q(True)
    def test_profile_selection(self):
        self.assertEqual(choose_profile(),'sw')
        self.assertEqual(choose_profile(neutral_visual=True),'grau')
        self.assertEqual(choose_profile(color_semantic=True),'farbe')
        self.assertEqual(choose_profile('Schwarz-Weiß',color_semantic=True),'sw')
        with self.assertRaises(ValueError): choose_profile('auto?')
        self.assertEqual(len({c.code for c in CATEGORIES.values()}),len(CATEGORIES))
        self.assertEqual(len({c.pattern for c in CATEGORIES.values()}),len(CATEGORIES))
        self.assertEqual(len({c.gray for c in CATEGORIES.values()}),len(CATEGORIES))
        with self.assertRaises(ValueError): category('unknown')

if __name__=='__main__': unittest.main()
