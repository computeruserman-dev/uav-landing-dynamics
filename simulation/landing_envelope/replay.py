"""Regenerate a full-window trajectory for either side of an archived pair."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from design import HERE,G,ROOT,approach,key,modify
from run import fingerprint

def replay(archive,study,pid,side,dest):
    assert not dest.exists()
    manifest=json.loads((archive/'manifest.json').read_text())
    assert fingerprint()['files']==manifest['inputs']['files']
    with gzip.open(archive/'pairs.csv.gz','rt') as f:
        row=next(r for r in csv.DictReader(f) if r['study']==study and r['pair_id']==pid)
    row['phase']=float(row['phase']) if row['phase'] else None
    a=approach(modify(row,ms=float(row['ms']),V=float(row['V'])),side)
    aid=row[side+'_id']
    dt=float(row['dt'])
    # Preserve the pinned clock type for content keys.
    window=json.loads(row['window'])
    assert aid==key([a['run_id'],a['args'],dt,window])
    dest.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'solve'
        subprocess.run(['clang++',*G['flags'],HERE/'engine.cpp','-o',exe],check=True)
        command=[aid,dt,window,*a['args'],'nodes.csv']
        d=json.loads(subprocess.check_output([exe],input=' '.join(map(str,command))+'\n',text=True,cwd=dest))
    assert d['stop']==row[side+'_stop']
    if row['status']=='complete':
        for k in ('P','P1','Q','az','leg_mm','R_min'):
            assert abs(float(row[side+'_'+k])-d[k])<1e-7
    (dest/'replay.json').write_text(json.dumps(dict(input=a,result=d),indent=2)+'\n')
    print(aid,d['end_s'],d['P'],d['energy_rel'])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('archive',type=Path)
    ap.add_argument('study')
    ap.add_argument('pair_id')
    ap.add_argument('side',choices=['r','p'])
    ap.add_argument('output',type=Path)
    o=ap.parse_args()
    replay(o.archive,o.study,o.pair_id,o.side,o.output)
