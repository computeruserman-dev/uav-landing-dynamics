"""H056. Compare E03 stop nodes and truncated work against the H025 integrator."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import random_rail as rr

sys.path.insert(0, str(rr.ROOT/'simulation/rail_pilot'))
import model
import metrics


def probe(exe, case, mount, descent, scale, limit, dt):
    # Both spring and damper scale with the pad mass on the retuned path.
    mass, spring, damping = (scale*v for v in rr.hardware(mount))
    rigid = mount == 'B'
    kg = 1250 if case == 'soft_gear' else 2500
    with patch.object(rr, 'hardware', return_value=(mass, spring, damping)), \
            patch.dict(rr.ac, gear_limit_m=limit):
        row, events, trace = rr.solve(exe, rr.harmonic(0), mount, descent, dt, kg=kg, trace=True)
    with patch.multiple(model, limit=limit, kg=kg, mp=mass,
                        kp=model.kp if rigid else spring,
                        wp=model.wp if rigid else (spring/mass)**.5):
        landing = model.Landing('B' if rigid else 'C', speed=descent,
                                zeta=.25 if rigid else int(mount[4:])/100)
        hist, _, stop = model.simulate(landing, dt, 1)
        error = metrics.energy_error(hist, descent)
    assert stop == ('gear' if rigid else 'compression')
    assert row['status'] == ('gear' if rigid else 'down') and row['peak_N'] is None
    assert row['stop_s'] < .4 and abs(row['stop_s']-(hist[-1].t-hist[0].t)) < 1e-9
    assert abs(trace[-1]['time_s']-row['stop_s']) < 1e-11
    assert all(t <= row['stop_s'] for _, t in events)
    assert len(trace) == len(hist)
    assert abs(trace[-1]['force_N']-hist[-1].force) < 1e-5
    assert abs(row['energy_error']-error) < 1e-9 and error < .001
    if rigid:
        reached = max(row[f'leg{i}_mm'] for i in range(1,5))
        target = 1000*limit
    else:
        reached = row['max_mm']
        target = 1000*rr.pad['compression_m']
        assert abs(trace[-1]['stroke_mm']-target) < 1e-7
        reactions = [mass*model.g+spring*p.u[3]+damping*p.u[7] for p in hist]
        assert abs(max(reactions)-row['max_R_N']) < 1e-5
        assert abs(min(reactions)-row['min_R_N']) < 1e-5
    assert abs(reached-target) < 1e-7
    if case == 'first_step':
        assert len(hist)==2 and 0 < row['stop_s'] < dt
    return dict(case=case, step_s=dt, stop=row['status'], stop_s=row['stop_s'],
                limit_mm=target, reached_mm=reached, last_trace_s=trace[-1]['time_s'],
                residual=row['energy_error'], pilot_residual=error)


def main(path):
    if not __debug__:
        raise SystemExit('Enable assertions')
    probes=[('H028_C40D10','C40D10',1.,1.,.03),
            ('light_C25D25','C25D25',1.5,.5,.03),
            ('soft_gear','B',1.5,1.,.03),
            ('first_step','B',1.,1.,.00015)]
    with TemporaryDirectory() as work:
        exe = Path(work)/'stop_test'
        rr.build(exe)
        rows = [probe(exe,*case,dt) for case in probes for dt in (.0005,.00025)]
    with path.open('x',newline='') as out:
        table=csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
        table.writeheader()
        table.writerows(rows)
    print('Eight terminal state and truncated work checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
