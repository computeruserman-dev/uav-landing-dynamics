"""H025 follow-up. Prescribe C's unloaded trajectory without its load feedback."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Landing, num, simulate
from metrics import summary, refinement
from run import write_table


def main(path):
    rows = []
    for phase in [0,90,270]:
        c = Landing('C',phase=phase)
        replay = Landing('B',phase=phase)
        replay.base = c.base-c.stroke
        tc, u, initial = c.approach()
        tr, v, first = replay.approach()
        assert abs(tc-tr)<1e-12 and initial==first
        p,q = c.evaluate(tc,u,True),replay.evaluate(tr,v,True)
        assert max(abs(x-y) for x,y in zip(p.gaps+p.rates,q.gaps+q.rates))<1e-12
        results = []
        for step in ['medium_s','fine_s']:
            dt = num[step]
            hist,i,stop = simulate(replay,dt,num['extension_cycles'])
            row,events = summary(replay,dt,hist,i,stop)
            results.append((row,events))
            rows.append(dict(nominal_base_deg=phase,step_s=dt,contact_s=tr,
                             closing_m_s=row['closing_m_s'],first_N=row['first_N'],
                             peak_N=row['peak_N'],peak_s=row['peak_s'],recontacts=row['recontacts'],
                             gear_max_m=row['gear_max_m'],energy_error=row['energy_error'],
                             status=row['status']))
            del hist
        check = refinement(*results)
        for r in rows[-2:]:
            r.update(check)
        print(rows[-1],flush=True)
    write_table(path,rows)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    main(parser.parse_args().output)
