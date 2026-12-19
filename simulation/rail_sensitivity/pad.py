"""H030 mass pathways for the three E04 candidates. Sequential hardware binding only."""
import argparse
import csv
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import sample


def table(path, rows):
    with path.open('x', newline='') as f:
        w = csv.DictWriter(f, rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def study(source, out, exe):
    hashes = json.loads((sample.ROOT/'data/rail_sensitivity/inputs.json').read_text())['source']
    for p, digest in hashes.items():
        assert sample.digest(source/p) == digest, p
    sys.path.insert(0, str(source/'simulation/rail_random'))
    import random_rail as rr
    sample.rr = rr
    rr.build(exe)
    original = rr.hardware
    runs, pairs, summary = [], [], []
    with (sample.ROOT/'data/rail_speed/pairs.csv').open() as f:
        reference = {r['run']:r for r in csv.DictReader(f)}
    rigid = {}

    def solve(phase, mount, step):
        return rr.solve(exe, rr.harmonic(phase), mount, 1.5, step, horizon=16)

    for mount in sample.mounts[1:]:
        base, spring, damper = original(mount)
        assert base == 4.7
        for mass, path in [(base,'reference')] + [(v,p) for v in (2.35,9.4) for p in ('fixed','retuned')]:
            scale = mass/base if path=='retuned' else 1
            hardware = mass, spring*scale, damper*scale
            group = []
            try:
                rr.hardware = lambda name: original('B') if name=='B' else hardware
                for phase in range(0,360,45):
                    key = f'{mount}_{path}_{mass}_{phase:03d}'
                    prev = None
                    static = 2.35*rr.ac['gravity_m_s2']/hardware[1]
                    if static >= rr.pad['compression_m']:
                        status, step = 'prelimit', None
                    else:
                        for step in sample.cfg['steps_s']:
                            if (phase,step) not in rigid:
                                rigid[phase,step] = solve(phase,'B',step)
                                runs.append(dict(run=f'B_{phase:03d}',dt_s=step,**rigid[phase,step][0]))
                            cur = rigid[phase,step], solve(phase,mount,step)
                            runs.append(dict(run=key,dt_s=step,**cur[1][0]))
                            if prev and all(sample.valid(a,b) for a,b in zip(prev,cur)):
                                break
                            prev = cur
                        b, c = cur[0][0], cur[1][0]
                        status = next((r['status'] for r in (b,c) if r['status']!='complete'),'complete')
                        if prev is cur and status not in ('prelimit','approach'):
                            status = 'numerical'
                    gain = rank = fit = reduction = old = None
                    if status == 'complete':
                        gain = b['peak_N']-c['peak_N']
                        reduction = 100*gain/b['peak_N']
                        old = 100*(1-prev[1][0]['peak_N']/prev[0][0]['peak_N'])
                        rank = 'lower' if min(old,reduction)>.5 else 'higher' if max(old,reduction)<-.5 else 'undecided'
                        fit = sample.eligible(c)
                        if path=='reference':
                            ref = reference[f'V150_{mount}_P{phase:03d}']
                            for field, col in [('peak_N','C_peak_N'), ('max_mm','max_mm'), ('min_R_N','min_R_N')]:
                                assert abs(c[field]-float(ref[col])) < (.02 if field=='max_mm' else .1)
                    group.append(dict(run=key,B_run=f'B_{phase:03d}',mount=mount,path=path,pad_kg=mass,
                                      phase_deg=phase,K_N_m=hardware[1],C_N_s_m=hardware[2],
                                      static_mm=1000*static,preload_mm=1000*mass*9.81/hardware[1],
                                      dt_s=step,status=status,rank=rank,eligible=fit,gain_N=gain,
                                      reduction_pct=reduction,previous_pct=old,
                                      **{k:c[k] if gain is not None else None for k in
                                         ('peak_N','gear_mm','max_mm','min_mm','min_R_N','leg_N','az_m_s2')}))
            finally:
                rr.hardware = original
            pairs.extend(group)
            good = [r for r in group if r['status']=='complete']
            row = dict(mount=mount,path=path,pad_kg=mass,planned=len(group),complete=len(good),
                       eligible=sum(r['eligible'] for r in good),tension=sum(r['min_R_N']<0 for r in good))
            for col in ('peak_N','max_mm','min_R_N'):
                worst = (min if col=='min_R_N' else max)(good,key=lambda r:r[col]) if len(good)==8 else None
                row[col] = worst[col] if worst else None
                row[col+'_run'] = worst['run'] if worst else None
            summary.append(row)
    assert len({(r['run'],r['dt_s']) for r in runs}) == len(runs)
    assert len({r['run'] for r in pairs}) == len(pairs) == 120
    assert all(r['status']=='complete' for r in pairs if r['path']=='reference')
    out.mkdir()
    for name, rows in [('runs',runs),('pairs',pairs),('summary',summary)]:
        table(out/(name+'.csv'), rows)
    print('Integrations',len(runs),'pairs',len(pairs),'complete',sum(r['complete'] for r in summary))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        study(args.source.resolve(),args.out,Path(tmp)/'solver')
