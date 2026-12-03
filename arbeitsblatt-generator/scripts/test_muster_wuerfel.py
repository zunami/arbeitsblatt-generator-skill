import unittest
from itertools import product
from muster_wuerfel import (AXES, SIDES, _triangle, pattern, reflect_key, mirror_closure,
    validate_seed_side, pentomino_strip, building, visible_faces, equivalence_groups,
    digit_candidates, closest_numbers, chain_steps)
from visual_math_quality_gate import convert


class PatternTests(unittest.TestCase):
    def test_reflection_matches_independent_vertex_transform(self):
        for n in (1,2,4,5):
            for x,y,s in product(range(n),range(n),SIDES):
                for axis in AXES:
                    with self.subTest(n=n,key=(x,y,s),axis=axis):
                        def t(a,b):
                            return {'vertical':(2*n-a,b),'horizontal':(a,2*n-b),
                                    'rising':(b,a),'falling':(2*n-b,2*n-a)}[axis]
                        dst=reflect_key(n,(x,y,s),axis)
                        self.assertEqual(frozenset(t(a,b) for a,b in _triangle(x,y,s)),_triangle(*dst))
                        self.assertEqual(reflect_key(n,dst,axis),(x,y,s))
    def test_quarter_area(self):
        for side in SIDES:
            a,b,c=sorted(_triangle(0,0,side))
            double_area=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
            self.assertEqual(double_area,2)  # 1/4 of doubled-lattice cell area
    def test_two_axes(self):
        given=pattern(4,[(0,3,'N','blue'),(1,2,'W','green')])
        answer=mirror_closure(4,given,['vertical','horizontal'])
        self.assertEqual(len(answer),8)
        for k,v in answer.items():
            for axis in ('vertical','horizontal'):
                self.assertEqual(answer[reflect_key(4,k,axis)],v)
        self.assertTrue(validate_seed_side(4,given,'vertical',-1))
        self.assertTrue(validate_seed_side(4,given,'horizontal',1))
    def test_diagonal_half_plane(self):
        given=pattern(4,[(1,1,'N','blue'),(1,1,'W','red'),(0,3,'all','green')])
        self.assertTrue(validate_seed_side(4,given,'rising',1))
        self.assertEqual(len(mirror_closure(4,given,['rising'])),12)
        with self.assertRaises(ValueError):
            validate_seed_side(4,pattern(4,[(1,1,'E','green')]),'rising',1)
    def test_reject_conflict_duplicate_and_outside(self):
        for bad in ([(0,0,'all','blue'),(0,0,'N','blue')],[(4,0,'N','red')],[(0,0,'N','purple2')]):
            with self.assertRaises(ValueError): pattern(4,bad)
        with self.assertRaises(ValueError):
            mirror_closure(4,pattern(4,[(0,0,'N','blue'),(3,0,'N','red')]),['vertical'])
    def test_pentomino(self):
        shape=[(0,0),(1,0),(2,0),(0,1),(2,1)]
        groups=pentomino_strip(shape,(4,0),4,15,2)
        self.assertEqual(len(set.union(*groups)),20)
        self.assertEqual(groups[-1],{(x+12,y) for x,y in shape})
    def test_bad_pentomino(self):
        shape=[(0,0),(1,0),(2,0),(0,1),(2,1)]
        for step,cols in [((1,0),15),((4,0),14)]:
            with self.assertRaises(ValueError): pentomino_strip(shape,step,4,cols,2)
        with self.assertRaises(ValueError): pentomino_strip([(0,0),(1,0),(2,0),(0,1),(4,1)],(5,0),2,12,2)


class BuildingTests(unittest.TestCase):
    def test_count_and_plan_orientation(self):
        heights=[[3,2,2],[1,1,0]]; cubes,total=building(heights)
        self.assertEqual(total,9); self.assertEqual(len(cubes),9)
        self.assertIn((0,1,2),cubes); self.assertNotIn((2,0,0),cubes)
        self.assertEqual({(x,y) for x,y,z in cubes}, {(0,1),(1,1),(2,1),(0,0),(1,0)})
    def test_exposed_faces(self):
        self.assertEqual(len(visible_faces([[1]])),3)
        self.assertEqual(len(visible_faces([[1,1]])),5)
        self.assertEqual(len(visible_faces([[2]])),5)
        for heights in ([[3,2,2],[1,1,0]],[[1,2],[1,1]],[[2,3],[1,2]]):
            cubes,_=building(heights); faces=visible_faces(heights)
            # Independently count exposed faces through neighbor membership.
            self.assertEqual(len(faces),sum((x+dx,y+dy,z+dz) not in cubes
                for x,y,z in cubes for dx,dy,dz in ((0,-1,0),(1,0,0),(0,0,1))))
            self.assertEqual(len({(s,frozenset(p)) for s,p in faces}),len(faces))
    def test_invalid_heights(self):
        for h in ([],[[0]],[[1],[1,2]],[[1,-1]],[[True]],[[1.5]]):
            with self.assertRaises(ValueError): building(h)


class PuzzleTests(unittest.TestCase):
    def test_mass_groups(self):
        self.assertEqual(equivalence_groups({'a':convert('1/2','t','kg'),'b':500,'c':convert('1.5','t','kg'), 'd':1500,'e':500}),[['a','b','e'],['c','d']])
    def test_digit_multiset(self):
        self.assertEqual(digit_candidates([0,2,2]),[202,220])
        self.assertEqual(digit_candidates([0,2,3],minimum=200,maximum=305,parity='odd'),[203])
        self.assertEqual(closest_numbers([90,110,120],100),[90,110])
    def test_chain(self):
        self.assertEqual(chain_steps(1200,2200,10000),4)
        self.assertEqual(chain_steps(9500,-1700,1000),5)
        for p in ((0,3,10),(10,2,0),(1,0,1),(1,2,1)):
            with self.assertRaises(ValueError): chain_steps(*p)

if __name__=='__main__': unittest.main()
