"""Read archived rows without importing a simulation or plot generator."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from math import asin, cos, exp, isclose, pi, radians, sin, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def index(rows, *keys):
    result = {tuple(x[k] for k in keys): x for x in rows}
    assert len(result)==len(rows)
    return result


def same(a,b):
    assert isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-10), (a,b)


def events(r):
    return [float(t) for t in r['switches_s'].split('|') if t]


def check(folder):
    for path,sha in json.loads((folder/'inputs.json').read_text())['sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha, path
    jobs=index(table(folder/'settings.csv'),'history')
    runs=index(table(folder/'runs.csv'),'history','step_us')
    checks=index(table(folder/'checks.csv'),'history','coarse_us','fine_us')
    replay=index(table(folder/'replay.csv'),'history')
    records=table(folder/'pairs.csv')
    pairs=index(records,'pair')
    summary=index(table(folder/'summary.csv'),'group')
    assert len(jobs)==527 and len(runs)==1581 and len(checks)==1054 and jobs.keys()==replay.keys()
    assert len(pairs)==451 and len(set((p['B'],p['C']) for p in records))==450
    steps=('125','62.5','31.25')
    for (key,),s in jobs.items():
        actual=radians(float(s['phase_deg']))+2*pi*1.25*float(s['contact_s'])
        same(-float(s['contact_s']),s['z_m'])
        same(0.93*cos(actual)/(2*pi*1.25)-float(s['s_m']),s['z_m'])
        same(1-0.93*sin(actual)-float(s['u_m_s']),s['closing_m_s'])
        assert float(s['closing_m_s'])>0
        if s['donor']=='B':
            assert float(s['s_m'])==float(s['u_m_s'])==0
        history=[runs[key,k] for k in steps]
        for x in history:
            assert x['status']=='complete' and x['stop']=='' and float(x['uncertain'])==0
            assert float(x['elapsed_s'])==40 and float(x['tail_gap_m'])<0
            assert float(x['dq_m'])<=1e-5 and float(x['dv_m_s'])<=1e-4
            assert float(x['energy_relative'])<=1e-3
            same(x['energy_relative'],float(x['error_J'])/(2.35/2))
            assert 0<float(x['gear_m'])<.03 and -.02<float(x['min_m'])<=float(x['max_m'])<.03
            ts=events(x)
            assert len(ts)==2*int(x['returns']) and all(t2>t1 for t1,t2 in zip([0]+ts,ts+[40]))
            assert float(x['episode'])==1+sum(t<float(x['peak_s']) for t in ts[1::2])
            assert float(x['cycle_N'])<=float(x['first_N'])<=float(x['peak_N'])
            if not ts or float(x['episode'])==1:
                same(x['first_N'],x['peak_N'])
        for a,b in zip(history,history[1:]):
            c=checks[key,a['step_us'],b['step_us']]
            assert c['accepted']=='True' and a['episode']==b['episode'] and a['returns']==b['returns']
            assert max([abs(float(a['peak_s'])-float(b['peak_s']))]+
                       [abs(x-y) for x,y in zip(events(a),events(b))])<=.0002
            assert max(abs(float(a[k])/float(b[k])-1) for k in ('first_N','peak_N','cycle_N'))<=.001
            assert max(abs(float(a[k])-float(b[k])) for k in ('min_m','max_m','gear_m'))<=2e-5
            if s['kind']=='C':
                assert float(a['reaction_N'])*float(b['reaction_N'])>0
        e=replay[key,]
        assert float(e['max_time_error_s'])<=.0002 and float(e['max_force_relative'])<=.001
        w2=4*float(s['per_leg_N_m'])*(1/2.35+(1/4.7 if s['kind']=='C' else 0))
        static=float(e['drive_m_s2'])/w2
        crest=float(e['x1_m'])
        damping=sqrt(w2)*float(s['alpha_s_m'])*crest/2
        minimum=static-(crest-static)*exp(-pi*damping/sqrt(1-damping*damping))
        same(minimum,e['frozen_min_m'])
        assert int(e['predicted'])==(minimum>0)
        if minimum>0 and s['kind']=='C':
            # In the linear approximation the force minimum precedes
            # the displacement minimum. Check its sign independently.
            phase=pi-2*asin(damping)
            assert static-(crest-static)*exp(-phase*damping/sqrt(1-damping*damping))>0
        assert int(e['recompressed'])==bool(e['valley_s'])
        if e['valley_s']:
            assert float(e['valley_acc_m_s2'])>0 and float(e['x2_m'])>1e-8
            assert float(e['crest_s'])<float(e['valley_s'])<float(e['next_crest_s'])
            assert not events(e) or float(e['next_crest_s'])<events(e)[0]
        else:
            assert events(e)
    expected_feet=set()
    observed={}
    for p in records:
        assert p['status']=='complete'
        for kind in 'BC':
            s=jobs[p[kind],]
            assert s['kind']==kind and s['donor']==('B' if p['group']=='restart' else kind)
            for key in ('per_leg_N_m','alpha_s_m','phase_deg')+(('r','zeta') if kind=='C' else ()):
                same(p[key],s[key])
        for measure in ('cycle','first','peak'):
            field=measure+'_N'
            ratios=[float(runs[p['C'],step][field])/float(runs[p['B'],step][field]) for step in steps]
            decision='higher' if min(ratios)>1.005 else 'lower' if max(ratios)<.995 else 'undecided'
            assert decision==p[measure+'_label']
            same(100*(1-ratios[-1]),p[measure+'_pct'])
            for side in 'BC':
                same(p[side+'_'+field],runs[p[side],steps[-1]][field])
        same(p['C_reaction_N'],runs[p['C'],steps[-1]]['reaction_N'])
        stage='grid' if p['group'] in ('map','reference') else p['group']
        stats=observed.setdefault(stage,Counter())
        r=replay[p['C'],]
        stats['pairs']+=1
        stats[decision]+=1
        stats[{('1','1'):'TP', ('1','0'):'FP', ('0','1'):'FN', ('0','0'):'TN'}[r['predicted'],r['recompressed']]]+=1
        if p['group']=='reference' or decision=='higher':
            expected_feet.update([p['B'],p['C']])
        if decision=='higher':
            assert float(p['B_episode'])==float(p['C_episode'])==1 and p['cycle_label']=='lower'
            assert float(r['valley_s'])<float(r['peak_s'])<float(r['next_crest_s'])
            same(r['second_N'],r['peak_N'])
            stats['second_peak_higher']+=1
            stats['positive_R_higher']+=int(float(p['C_reaction_N'])>0)
    for stage,counts in observed.items():
        for k,v in summary[stage,].items():
            if k!='group':
                assert counts[k]==int(v)
    feet=table(folder/'four_feet.csv')
    assert len(feet)==len(expected_feet)==85 and {r['history'] for r in feet}==expected_feet
    for x in feet:
        assert float(x['energy_relative'])<.001 and float(x['time_error_s'])<.0002
        assert float(x['force_relative'])<.001 and float(x['initial_error_SI'])<1e-10
    old=index(table(ROOT/'data/touchdown_restart/runs.csv'),'run')
    for id_,label in [('B0018','B_B'),('C0019','C10_C10'),('C0020','B_C10')]:
        for level,step in [(2,'125'),(3,'62.5')]:
            for field in ('cycle_N','peak_N','peak_s','gear_m','min_m','max_m'):
                same(old[f'91.5_{label}_{level}',][field],runs[id_,step][field])
    trace=table(folder/'trace.csv')
    assert len(trace)==2881
    for i,t in enumerate(trace):
        same(t['elapsed_s'],i/16000)
        q=float(t['pad_m_s'])-float(t['aircraft_m_s'])
        same(q,t['closing_m_s'])
        same(10000*max(0,float(t['x_m']))*max(0,1+q/3),t['force_N'])
    print('Verified 451 rows, 450 unique comparisons, 527 histories, 85 four-foot checks and H044 overlaps.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    check(parser.parse_args().data)
