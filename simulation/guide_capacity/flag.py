"""Recover unresolved gap-turn events from the last supplementary grids."""
import csv
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from paired import instrument, mixed, rr, s
from refine import rows


def observe(src):
    changes=[
        ('constexpr double missing=-1e90;', '''constexpr double missing=-1e90;
    double count=0,time=missing,footID=missing,gap=missing;'''),
        ('                        unresolved=true;', '''                    {
                        if (++count == 1) {
                            time=t-dt+dt*(l+r)/2;
                            footID=i+1;
                            gap=valueAtTurn;
                        }
                        unresolved=true;
                    }'''),
        ('peakRoll,peakPitch})print(v);',
         'peakRoll,peakPitch,count,time,footID,gap})print(v);')]
    for a,b in changes:
        assert src.count(a)==1
        src=src.replace(a,b)
    return src


def run(data):
    result=[]
    xs={x['task']:x for x in mixed()}
    fields=['turns','time_s','foot_id','gap_m']
    with TemporaryDirectory() as tmp:
        s.exe=Path(tmp)/'observe'
        instrument.build(rr,s.exe,observe)
        rr.KEYS.extend(fields)
        for r in rows(data/'extra.csv.gz'):
            if r['status']!='numerical':
                continue
            x=dict(xs[r['task']],ramp=float(r['ramp_s']))
            summary,events,_=s.solve(x,float(r['dt_s']),r['mount'])
            assert summary['status']==r['status'] and json.loads(r['events'])==[list(e) for e in events]
            assert summary['turns']>=1 and abs(summary['gap_m'])<=1e-8
            result.append({**{k:r[k] for k in ('task','mount','ramp_s','dt_s')},
                           **{k:summary[k] for k in fields}})
    with (data/'flag.csv').open('x',newline='') as f:
        writer=csv.DictWriter(f,result[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)


if __name__=='__main__':
    assert __debug__
    run(Path(sys.argv[1]))
