"""E03 read-only audit. Independently rebuild accepted paired reductions and summaries."""
import collections
import csv
import gzip
import json
import math
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_random'))
from run import digest, hashes, tasks, cfg, seeds, rr


def table(folder, name):
    path = folder/(name+'.csv')
    stream = gzip.open(str(path)+'.gz', 'rt') if name in ('events','trace') else path.open()
    with stream:
        return list(csv.DictReader(stream))


def finite(x):
    y = float(x)
    assert math.isfinite(y)
    return y


def check(folder):
    meta = json.loads((folder/'inputs.json').read_text())
    assert cfg == meta['design'] and meta['inputs'] == hashes() and seeds == meta['seeds']
    assert len(set(seeds))==3 and len(meta['outputs'])==9
    for name, expected in meta['outputs'].items():
        assert digest(folder/name) == expected
    pilot = meta['pilot']
    mounts = cfg['mounts'][:2] if pilot else cfg['mounts']
    plan = {z['task']:z for z in tasks(pilot)}
    assert len(plan)==(2 if pilot else 116)
    assert sum(z['variant'] in ('slow','fast') for z in plan.values())==(2 if pilot else 72)
    assert len(table(folder,'regression'))==38
    assert len(table(folder,'quality'))==9
    assert not table(folder,'exclusions')
    runs, events = {}, collections.defaultdict(list)
    for e in table(folder,'events'):
        key = e['run_id'],finite(e['step_s'])
        seq = events[key]
        t, foot = finite(e['time_s']), int(e['foot'])
        assert int(e['sequence'])==len(seq) and 1<=abs(foot)<=4 and (not seq or seq[-1][1]<=t)
        seq.append((foot,t))
    for r in table(folder,'runs'):
        key = r['run_id'],finite(r['step_s'])
        assert key not in runs and key in events and r['mount'] in mounts
        assert r['run_id']==r['task']+'_'+r['mount']
        assert all(str(v)==r[k] for k,v in plan[r['task']].items())
        assert r['status']=='complete' and not r['stop_s']
        full = dict(status='complete')
        for field in rr.KEYS:
            raw = r[field]
            full[field] = finite(raw) if raw else None
        assert full['energy_error']<=.001 and full['gear_mm']<30
        assert full['gear_mm']==max(full[f'leg{j}_mm'] for j in range(1,5))
        assert full['leg_N']==full[f"foot{int(full['foot'])}_N"]
        assert full['leg_N']==max(full[f'foot{j}_N'] for j in range(1,5))
        assert full['peak_N']>=full['first_N']>=full['cycle_N']>0
        assert math.isclose(full['peak_N']/2.35-9.81,full['az_m_s2'],abs_tol=1e-10)
        assert all(0<=full[k]<=float(r['horizon_s']) for k in ('peak_s','cycle_s','first_s'))
        if r['mount']=='B':
            assert all(full[k] is None for k in ('min_mm','max_mm','min_R_N','max_R_N'))
        else:
            assert -20<full['min_mm']<=full['max_mm']<30
            assert full['min_R_N']<=full['max_R_N']
        contacts, returns = set(), -1
        for foot,t in events[key]:
            assert 0<=t<=float(r['horizon_s'])
            if foot>0:
                assert foot not in contacts
                returns += not contacts
                contacts.add(foot)
            else:
                contacts.remove(-foot)
        assert full['returns']==returns
        runs[key] = full, events[key], r['modes_sha256']
    assert len(runs)==2*len(plan)*len(mounts)==len(events)
    summary, seen = collections.defaultdict(list), set()
    for p in table(folder,'pairs'):
        k = p['mount']
        assert k in mounts[1:] and (p['task'],k) not in seen
        seen.add((p['task'],k))
        assert all(str(v)==p[field] for field,v in plan[p['task']].items())
        lo,hi = cfg['steps_s'][:2]
        assert finite(p['step_s'])==hi and p['status']=='complete'
        for letter, mount in [('B','B'),('C',k)]:
            run = p[letter+'_run']
            assert run==p['task']+'_'+mount
            assert rr.gate(runs[run,lo],runs[run,hi])
            assert finite(p[letter+'_peak_N'])==runs[run,hi][0]['peak_N']
        ratios = []
        for dt in lo,hi:
            b,c = (runs[p[tag+'_run'],dt] for tag in ('B','C'))
            assert b[2]==c[2]
            ratios.append(c[0]['peak_N']/b[0]['peak_N'])
        assert math.isclose(100*(1-ratios[-1]),finite(p['reduction_pct']))
        assert p['ranking']==('lower' if max(ratios)<.995 else 'higher' if min(ratios)>1.005 else 'undecided')
        assert p['tension']==str(c[0]['min_R_N']<0)
        summary[p['variant'],k].append(p)
    assert len(seen)==len(plan)*(len(mounts)-1)
    for r in table(folder,'summary'):
        part = summary.pop((r['variant'],r['mount']))
        vals = [finite(p['reduction_pct']) for p in part]
        assert len(vals)==int(r['planned'])==int(r['complete']) and int(r['unresolved'])==0
        for field in ('lower','higher','undecided'):
            assert sum(p['ranking']==field for p in part)==int(r[field])
        assert sum(p['tension']=='True' for p in part)==int(r['tension'])
        for fn in min,statistics.median,max:
            assert fn(vals)==finite(r[fn.__name__+'_pct'])
    assert not summary
    print('Verified',len(runs),'integrations,',len(seen),'pairs and all phase-free summaries')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check(Path(sys.argv[1]))
