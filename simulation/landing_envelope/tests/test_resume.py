"""Deliberately abandon a partial block and test recovery in an empty sandbox."""
from pathlib import Path
import tempfile
import unittest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run import approach,attempt,batch,clock,init,load_raw,path_for,pilot

class Resume(unittest.TestCase):
    def test_interrupted(self):
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp)
            init(work)
            row=next(pilot())
            t,steps=clock(row['base'])
            rigid=approach(row,'r')
            initial=attempt(work,[rigid],[0],t,steps)[rigid['run_id'],0]
            path=path_for(work,initial['id'])
            filetime=path.stat().st_mtime_ns
            init(work)
            rows,history=batch((work,[row],2,None))
            self.assertEqual(len(history),2)
            self.assertEqual(rows[0]['status'],'complete')
            self.assertEqual(filetime,path.stat().st_mtime_ns)
            self.assertEqual(load_raw(work,initial['id']),initial)
            # A valid compressed file with a changed checksum must be rejected.
            blob=path.read_bytes()
            path.write_bytes(bytes([blob[0]^1])+blob[1:])
            with self.assertRaises(AssertionError):
                batch((work,[row],2,None))
            (work/'inputs.json').write_text('{}')
            with self.assertRaises(ValueError):
                init(work)
