"""Reproduce the deterministic pilot in a new output directory."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import platform
from pathlib import Path

from model import (ROOT, CONFIG, Landing, carrier, cases, freq, num, pad, simulate)
from metrics import refinement, summary


def write_table(path, rows):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v,'.12g') if isinstance(v,float) else v
                             for k,v in row.items()})


def design():
    """B is reused for damping-only contrasts. Names encode the varied quantity."""
    yield 'A', 'stationary', Landing('A')
    for phase in cases['base_phases_deg']:
        for k in 'BC':
            yield k+str(phase), 'phase', Landing(k,phase)
    for phase in cases['roll_phases_deg']:
        for k in 'BC':
            yield k+'R'+str(phase), 'roll', Landing(k,roll=phase)
    for v in cases['other_speeds_m_s']:
        for k in 'BC':
            yield k+'V'+str(v), 'speed', Landing(k,speed=v)
    for z in cases['other_zeta']:
        yield 'CD'+str(z), 'damping', Landing('C',zeta=z)


def trajectory(path, hist):
    def records():
        for p in hist:
            row = dict(elapsed_s=p.t-hist[0].t, t_s=p.t, base_m=p.b,
                       surface_m=p.b-p.u[3], F1_N=p.force, az_m_s2=p.rhs[4])
            row.update(zip(('z_m','phi_rad','theta_rad','s_m','vz_m_s',
                            'vphi_rad_s','vtheta_rad_s','vs_m_s'),p.u))
            for i in range(4):
                row[f'g{i+1}_m'] = p.gaps[i]
                row[f'N{i+1}_N'] = p.loads[i]
            yield row
    with gzip.GzipFile(filename=str(path),mode='xb',mtime=0) as binary:
        with io.TextIOWrapper(binary,newline='') as f:
            rows = records()
            first = next(rows)
            writer = csv.DictWriter(f,fieldnames=list(first))
            writer.writeheader()
            writer.writerow(first)
            writer.writerows(rows)


def label(eta):
    if abs(eta-1) <= num['ratio_guard']:
        return 'near_tie'
    return 'lower' if eta<1 else 'higher'


def paired(results, checks):
    rows = []
    for name in results:
        if not name.startswith('C'):
            continue
        b = 'B0' if name.startswith('CD') else 'B'+name[1:]
        top,previous = ('extra','fine') if 'extra' in results[name] else ('fine','medium')
        x,y = results[b][top],results[name][top]
        eligible = checks[b]['passed'] and checks[name]['passed']
        row = dict(B=b, C=name, step_s=y['step_s'], family=y['family'], base_phase_deg=y['base_phase_deg'],
                   roll_phase_deg=y['roll_phase_deg'], speed_m_s=y['speed_m_s'], zeta=y['zeta'],
                   peak_B_N=x['peak_N'], peak_C_N=y['peak_N'], B_status=x['status'], C_status=y['status'])
        for metric,key in [('first','first_N'), ('whole','peak_N')]:
            ratio = y[key]/x[key]
            other = results[name][previous][key]/results[b][previous][key]
            row['eta_'+metric] = ratio if eligible else None
            row[metric+'_ranking'] = (label(ratio) if eligible and label(ratio)==label(other)
                                      else 'unresolved')
        rows.append(row)
    return rows


def main(out, uniform):
    if not __debug__:
        raise RuntimeError('Use assertions for the carrier transfer')
    out.mkdir(parents=True,exist_ok=False)
    runs,events,checks,results = [],[],{},{}
    refinements = []
    depth = 0 if uniform else num['switch_bisections']
    for name,family,model in design():
        results[name] = {}
        levels = ['medium','fine']
        if name in ('A','B0','C0'):
            levels.insert(0,'coarse')
        if family=='roll' and not uniform:
            levels.append('extra')
        summaries = {}
        for level in levels:
            dt = num[level+'_s']
            history,initial,stop = simulate(model,dt,num['extension_cycles'],depth)
            for window in ('cycles','extension_cycles'):
                n = round(num[window]/(freq*dt))
                row,ev = summary(model,dt,history[:n+1],initial,stop if len(history)<=n+1 else '')
                row = dict(run=name,family=family,grid=level,planned_cycles=num[window],
                           roll_phase_deg=int(name[2:]) if family=='roll' else None,
                           zeta=(float(name[2:]) if family=='damping' else pad['zeta'])
                           if model.isolated else None,**row)
                runs.append(row)
            summaries[level] = row,ev
            results[name][level] = row
            if level==levels[-1]:
                events.extend(dict(run=name,**e) for e in ev)
                if name in ('B0','C0'):
                    trajectory(out/(name+'.csv.gz'),history)
            del history
        for low,high in zip(levels,levels[1:]):
            checks[name] = dict(run=name,grid_from=low,grid_to=high,
                                classification_grid=high==levels[-1],
                                **refinement(summaries[low],summaries[high]))
            refinements.append(checks[name])
        print(name,row['status'],round(row['peak_N'],4),checks[name],flush=True)
    write_table(out/'runs.csv',runs)
    write_table(out/'events.csv',events)
    write_table(out/'refinement.csv',refinements)
    write_table(out/'pairs.csv',paired(results,checks))
    sources = [CONFIG,Path(carrier.__file__),*sorted(Path(__file__).parent.glob('*.py'))]
    meta = dict(switch_bisections=depth,python=platform.python_version(),sha256={
        str(p.resolve().relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
    (out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--uniform',action='store_true',help='Repeat the initial unsplit trial')
    args = parser.parse_args()
    main(args.output,args.uniform)
