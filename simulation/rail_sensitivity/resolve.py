"""Post-screen diagnostics only. Preserve all primary denominators."""
import csv
from pathlib import Path
import sys
import tempfile
import sample as s

source,folder=map(Path,sys.argv[1:])
sys.path.insert(0,str(source/'simulation/rail_random'))
import random_rail as rr

if not __debug__:
    raise SystemExit('Enable assertions')
s.rr=rr
rows=[]
with tempfile.TemporaryDirectory() as d:
    s.exe=Path(d)/'solver'
    rr.build(s.exe)
    for i in (313,890):
        x=s.inputs('mixed',i)
        for mount in s.mounts:
            prev=None
            for step in (6.25e-5,3.125e-5,1.5625e-5):
                new=s.solve(x,step,mount)
                row=new[0]
                rows.append(dict(task=x['task'],mount=mount,step_s=step,status=row['status'],
                                 gate=None if prev is None else rr.gate(prev,new),
                                 peak_N=row['peak_N'],energy=row['energy_error'],returns=row['returns'],
                                 n_events=len(new[1]),min_R_N=row['min_R_N']))
                prev=new
with (folder/'diagnostic.csv').open('x',newline='') as out:
    w=csv.DictWriter(out,rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
