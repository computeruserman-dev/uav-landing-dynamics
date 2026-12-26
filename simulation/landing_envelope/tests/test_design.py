import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from design import approach, plan, pilot, validate, modify, record

class Pairing(unittest.TestCase):
    def test_identity(self):
        rows=plan()
        ids={x['arrival_id'] for x in rows}
        self.assertEqual(len(ids),4080)
        self.assertEqual(len(list(pilot())),30)
        first=rows[:12]
        self.assertEqual(len({approach(r,'r')['run_id'] for r in first}),1)
        self.assertEqual(len({approach(r,'p')['run_id'] for r in first}),12)
        with self.assertRaises(AssertionError):
            record('stationary',1,0,0,'C25D25')

    def test_mismatch(self):
        row=record('rail_pitch',.05,80,91.5,'C25D10')
        a=approach(row,'p')
        validate(row,a)
        for bad in [dict(a,g1=a['g2'],g2=a['g1']),dict(a,q1=-a['q1']),
                    dict(a,theta0=-a['theta0']),dict(a,args=a['args'][:-2]+[80,0])]:
            with self.assertRaises(AssertionError):
                validate(row,bad)
        with self.assertRaises(AssertionError):
            validate(modify(row,phase=90),a)
        with self.assertRaises(AssertionError):
            validate(dict(row,phase=90),a)

    def test_contact(self):
        for row in pilot():
            for side in ['r','p']:
                a=approach(row,side)
                validate(row,a)
                self.assertTrue(a['monotone'])
                self.assertGreater(min(a['q1'],a['q2']),0)
