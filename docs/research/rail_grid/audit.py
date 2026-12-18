"""Verify and aggregate the H027 files, without integrating a new landing."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from math import isclose
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_grid'))
import batch
from batch import cfg, model, metrics, num, read, write_table


def near(a,b):
    assert isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-9), (a,b)


def check_binding():
    """Use a different pad mass to reveal any H025 mass left in calculations."""
    original = (model.mp,model.wp,model.kp,metrics.mp,metrics.kp)
    row = next(r for r in read(batch.screen) if r['mu']=='1' and r['r']=='0.2'
               and r['zeta']=='0.5')
    mount = {k:float(v) for k,v in row.items() if k in
             ('mu','pad_kg','r','zeta','K_N_m','C_N_s_m','empty_peak_mm')}
    with batch.bound_mount(mount,90) as c:
        mass, stiffness, damping = mount['pad_kg'],mount['K_N_m'],mount['C_N_s_m']
        near(metrics.mp,mass)
        near(metrics.kp,stiffness)
        p = c.evaluate(0.02,(model.h+.15,0,0,.002,0,0,0,.2),True)
        assert not p.force
        near(p.rhs[7],-model.w**2*p.b-(stiffness*.002+damping*.2)/mass)
        near(p.energy,model.m*model.g*.15+.5*mass*.2**2+.5*stiffness*.002**2)
        near(p.power,-mass*model.w**2*p.b*.2-damping*.2**2)
    assert original==(model.mp,model.wp,model.kp,metrics.mp,metrics.kp)


def check_diagnostics(folder, series):
    """Only the first 0.8 s are compared on the extra grid."""
    detail = read(folder/'reaction.csv')
    phases = read(folder/'phase_checks.csv')
    assert len(detail)==24 and len(phases)==32
    for x in detail:
        name = x['mount'] + '_P' + x['phase_deg'].zfill(3)
        near(x['medium_N'],series[name][0]['min_mount_N'])
        near(x['fine_N'],series[name][1]['min_mount_N'])
        near(x['minimum_N'],sum(float(x[k]) for k in ['preload_N','spring_N','damper_N']))
        assert 0 <= float(x['time_s']) <= 1/model.freq
        assert x['same_sign']=='True' and abs(float(x['minimum_N'])-float(x['fine_N']))<.0013
    for row in phases:
        assert row['passed']==row['same_sign']=='True' and row['status']=='resolved'
        assert (float(row['previous_min_N'])<0)==(float(row['minimum_N'])<0)
        assert float(row['energy_error'])<=num['balance_relative']
    for key,field,start,expected in [
            ('C15D10','minimum_N',45,60),('C15D10','minimum_N',135,155),
            ('C20D10','recontacts',180,210),('C20D10','recontacts',315,340)]:
        col = 'min_mount_N' if field=='minimum_N' else field
        vals = {int(p['phase_deg']):float(p[field]) for p in phases
                if p['mount']==key and start<int(p['phase_deg'])<start+45}
        for deg in (start,start+45):
            vals[deg]=float(series[f'{key}_P{deg%360:03d}'][-1][col])
        if field=='minimum_N':
            vals={k:v<0 for k,v in vals.items()}
        assert [d for d in range(start,start+45,5) if vals[d]!=vals[d+5]]==[expected]
    print('Reaction decomposition, third-grid minima and four phase brackets checked.')


def audit(folder):
    inputs = json.loads((folder/'inputs.json').read_text())
    for name,digest in inputs['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest, name
    check_binding()
    settings = batch.settings()
    series = defaultdict(list)
    for row in read(folder/'runs.csv'):
        series[row['run']].append(row)
    assert len(series)==104
    if (folder/'phase_checks.csv').exists():
        check_diagnostics(folder,series)
    runs = {key:items[-1] for key,items in series.items()}
    refs = {r['run']:r for r in read(folder/'refinement.csv') if r['final']=='True'}
    assert refs.keys()==runs.keys()
    counts = Counter()
    contacts = defaultdict(set)
    for e in read(folder/'events.csv'):
        name,leg = e['run'],e['foot']
        if e['event']=='strike':
            assert float(e['gap_rate_m_s'])<0 and leg not in contacts[name]
            if not contacts[name] and float(e['elapsed_s'])>0:
                counts[name]+=1
            contacts[name].add(leg)
        else:
            assert e['event']=='release' and float(e['gap_rate_m_s'])>0
            contacts[name].remove(leg)
    for key,r in runs.items():
        assert r['retained']=='True' and sum(p['retained']=='True' for p in series[key])==1
        assert int(r['recontacts'])==counts[key]
        near(r['az_max_m_s2'],float(r['peak_N'])/model.m-model.g)
        assert float(r['peak_N'])>=float(r['first_N'])
        near(r['peak_increment_N'],float(r['peak_N'])-model.m*model.g)
        if refs[key]['passed']=='True':
            assert contacts[key]==set('1234') and r['status']=='resolved'
            assert float(r['min_clearance_m'])>0 and float(r['repeat_m'])<=num['repeat_m']
            assert float(r['repeat_m_s'])<=num['repeat_m_s']
            assert float(r['energy_error'])<=num['balance_relative']
            assert refs[key]['sequence_same']=='True'
            for field,lim in [('event_change_s','event_s'),('load_change','peak_relative'),
                              ('travel_change_m','travel_m')]:
                assert float(refs[key][field])<=num[lim]
            near(r['duration_s'],cfg['cycles']/model.freq)
    pilot = read(folder/'pilot_comparison.csv')
    assert len(pilot)==36 and len({p['run'] for p in pilot})==18
    groups = defaultdict(list)
    for p in read(folder/'pairs.csv'):
        b,c = runs[p['rigid_run']],runs[p['run']]
        assert b['kind']=='B' and c['kind']=='C'
        assert p['phase_deg']==c['base_phase_deg']==b['base_phase_deg']
        assert p['mount']==c['mount']
        assert float(b['speed_m_s'])==float(c['speed_m_s'])==cfg['speed_m_s']
        for k,v in settings[p['mount']].items():
            near(p[k],v)
        good = all(refs[q['run']]['passed']=='True' for q in (b,c))
        assert good==(p['resolved']=='True')
        for name,col in [('first','first_N'),('whole','peak_N')]:
            if good:
                eta = float(c[col])/float(b[col])
                near(p['eta_'+name],eta)
                if p[name+'_rank']!='unresolved':
                    assert p[name+'_rank']==batch.label(eta)
            else:
                assert not p['eta_'+name] and p[name+'_rank']=='unresolved'
        groups[p['mount']].append(p)
    assert groups.keys()==settings.keys()
    for phase in cfg['phase_deg']:
        points = [p for rows in groups.values() for p in rows if int(p['phase_deg'])==phase]
        for fixed,varied in [('zeta','r'),('r','zeta')]:
            for value in cfg[fixed]:
                ordered = sorted([p for p in points if float(p[fixed])==value],
                                 key=lambda p:float(p[varied]))
                for left,right in zip(ordered,ordered[1:]):
                    for grid_index in (0,1):
                        a,b = (series[p['run']][grid_index] for p in (left,right))
                        direction = 1 if varied=='r' else -1
                        assert direction*(float(a['peak_N'])-float(b['peak_N']))>0
                        assert direction*(float(b['stroke_max_m'])-float(a['stroke_max_m']))>0
    peaks = defaultdict(float)
    with gzip.open(folder/'early.csv.gz','rt') as f:
        for sample in csv.DictReader(f):
            near(sample['az_m_s2'],float(sample['F1_N'])/model.m-model.g)
            k = sample['run']
            peaks[k]=max(peaks[k],float(sample['F1_N']))
    assert len(peaks)==13
    for name,peak in peaks.items():
        if float(runs[name]['peak_s'])<=cfg['trace_s']:
            near(peak,runs[name]['peak_N'])
    result=[]
    for key,params in settings.items():
        group=groups[key]
        assert sorted(int(p['phase_deg']) for p in group)==cfg['phase_deg']
        ranks={p['whole_rank'] for p in group}
        rank=('unresolved' if 'unresolved' in ranks else next(iter(ranks)) if len(ranks)==1 else 'mixed')
        stats=dict(mount=key,**params,phases=len(group),classification=rank,
                   reversals=sum({p['whole_rank'],p['first_rank']}=={'higher','lower'} for p in group),
                   tension_cases=sum(float(p['C_min_mount_N'])<0 for p in group))
        for field,fun,tag,scale in [
                ('eta_whole',min,'eta_low',1),('eta_whole',max,'eta_high',1),
                ('C_peak_N',max,'worst_N',1),('C_az_max_m_s2',max,'max_az_m_s2',1),
                ('C_min_m',min,'min_mm',1000),('C_max_m',max,'max_mm',1000),
                ('C_gear_m',max,'leg_mm',1000),('C_min_mount_N',min,'min_mount_N',1),
                ('C_recontacts',min,'min_recontacts',1),('C_recontacts',max,'max_recontacts',1)]:
            if all(p[field] for p in group):
                value = fun(float(p[field]) for p in group)
                stats[tag] = scale*value
                stats[tag+'_deg'] = '|'.join(p['phase_deg'] for p in group if float(p[field])==value)
            else:
                stats[tag]=stats[tag+'_deg']=None
        result.append(stats)
    print('Input hashes, parameter binding, pilot, grid, events, early traces and pairing checked.')
    print('Pair ranks',Counter(p['whole_rank'] for group in groups.values() for p in group))
    return result


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('summary',type=Path,help='New summary CSV')
    args=parser.parse_args()
    write_table(args.summary,audit(args.folder))
