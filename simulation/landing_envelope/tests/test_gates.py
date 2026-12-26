"""Counterexamples to pooling episodes or treating missing values as reduction."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from compare import direction, gain, merge, near
from refine import midpoint, edges, trigger
from design import record

class Gates(unittest.TestCase):
    def test_signs(self):
        self.assertIsNone(gain(0.,20.))
        self.assertEqual(direction(None),'unresolved')
        self.assertEqual(direction(gain(28.,31.)),'amplification')
        for v in (.5,-.5):
            self.assertEqual(direction(v),'within_band')
            self.assertTrue(near(v-.01,v+.01,v))

    def test_valley_and_flight(self):
        d=dict(peak_episode=1,peak_cycle=3,cycles=[
            [1,1,0,1,10,.6,.4,.5,.366,1],[1,2,1,2,12,1.4,.7,1.5,.5,1],
            [1,3,2,3,21,2.6,.8,2.5,0,2],[2,1,4,5,20,4.4,.5,4.5,0,2]])
        self.assertEqual(merge(d,0),(10,3))
        self.assertEqual(merge(d,.05),(12,2))
        self.assertEqual(merge(d,1),(21,1))

    def test_circular(self):
        rows=[record('rail_pitch',.1,80,a,'C25D10') for a in [0,345]]
        a,b=list(edges(rows,'phase',True))[-1]
        self.assertEqual(midpoint(a,b,'phase')['phase'],352.5)
        self.assertIn('status',trigger(dict(a,status='complete'),dict(b,status='rigid_stop')))
