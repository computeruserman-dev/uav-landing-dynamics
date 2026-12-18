"""H039. Audit both batches and produce signed changes and complete-phase summaries."""
from collections import defaultdict,Counter
import argparse
import csv
import json
import sys
from pathlib import Path

from verify import verify, near, check_reaction, m, g, ROOT
sys.path.insert(0,str(ROOT/'simulation/mount_heave'))
from grid import read, write, num, cfg, digest, source, design
import local
from select_replay import select


def key(p):
    return tuple(float(p[k]) for k in ('r','zeta','speed_m_s','phase_deg'))


def classify(x,y):
    guard = 100*num['ratio_guard']
    if min(x,y)>guard:
        return 'lower'
    if max(x,y)<-guard:
        return 'higher'
    return 'undecided'


def reduction(b,c,k):
    return 100*(1-float(c[k])/float(b[k]))


def compare(folder, name, replay):
    batch = folder/name
    verify(batch)
    runs = {r['run']:r for r in read(batch/'runs.csv')}
    rows = read(batch/'selection.csv')
    planned = (design if name=='primary' else local.design)()
    assert [(p['stage'],*key(p)) for p in rows]==planned[1]
    assert read(batch/'screen.csv')==[{k:str(v) for k,v in row.items()} for row in planned[0]]
    for p in rows:
        x,y,b,c = (runs[p[t]] for t in ('low_B','low_C','B','C'))
        if p['stage']=='slow':
            assert min(abs(angle-float(c['surface_deg'])) for angle in cfg['surface_angles_deg'])<1e-8
        assert all(a['status'] in ('stop','complete') for a in (x,y,b,c))
        status = 'both' if b['stop'] and c['stop'] else ('B' if b['stop'] else 'C' if c['stop'] else 'complete')
        row = dict(p,batch=name,status=status,B_stop=b['stop'],C_stop=c['stop'])
        for k,label in [('cycle_N','cycle'),('first_N','first'),('peak_N','whole'),('az_m_s2','az')]:
            row[label+'_pct']=row[label+'_label']=None
            if status=='complete':
                a,z = reduction(x,y,k),reduction(b,c,k)
                row[label+'_pct']=z
                row[label+'_label']=classify(a,z)
        row['grid_delta_pp']=abs(row['whole_pct']-reduction(x,y,'peak_N')) if status=='complete' else None
        for a in (b,c):
            for k in ('contact_s','closing_m_s','cycle_N','first_N','peak_N','peak_s','episode',
                      'returns','az_m_s2','gear_m'):
                row[a['kind']+'_'+k]=float(a[k])
        for k in ('surface_deg','min_m','max_m','reaction_N'):
            row['C_'+k]=float(c[k])
        row['replay_pct']=None
        ids = [name+'_'+p[k] for k in 'BC']
        if status=='complete' and all(i in replay for i in ids):
            row['replay_pct']=reduction(replay[ids[0]],replay[ids[1]],'peak_N')
        if row['whole_label']=='higher':
            assert row['replay_pct'] < -100*num['ratio_guard']
        if row['az_label']=='higher':
            # With thrust off, the maximum acceleration coincides with peak force.
            assert all(i in replay for i in ids), p['pair']
            bz,cz = (float(replay[i]['peak_N'])/m-g for i in ids)
            assert bz>0 and cz/bz>1+num['ratio_guard'], p['pair']
        yield row


def summary(rows):
    grouped = defaultdict(list)
    for p in rows:
        if p['stage']=='main':
            grouped[key(p)[:3]].append(p)
    for (r,z,u),points in grouped.items():
        good = [p for p in points if p['status']=='complete']
        assert len(points)==24
        stats = dict(r=r,zeta=z,speed_m_s=u,complete=len(good),
                     B_only=sum(p['status']=='B' for p in points),
                     C_only=sum(p['status']=='C' for p in points),
                     both=sum(p['status']=='both' for p in points),
                     tension_complete=sum(p['C_reaction_N']<0 for p in good))
        for label in ('lower','higher','undecided'):
            stats[label]=sum(p['whole_label']==label for p in good)
        for field,fn in [('low_pct',min),('high_pct',max)]:
            stats[field]=fn(p['whole_pct'] for p in good) if len(good)==24 else None
        yield stats


def overlaps(rows,parent):
    old = {}
    for path in list(cfg['sources'])[1:]:
        for a in csv.DictReader(source(path,parent).decode().splitlines()):
            if a['family']=='V' and a['stage'] in ('main','phase','local'):
                old.setdefault((float(a['speed_m_s']),float(a['phase_deg'])),a)
    matched = set()
    count = 0
    for p in rows:
        r,z,u,d = key(p)
        if r!=.25 or z!=.25 or (u,d) not in old:
            continue
        a = old[u,d]
        assert p['status']==a['status']
        for kind in 'BC':
            # Compare retained values even when H038 used a different fine grid.
            k=kind+'_peak_N'
            assert abs(p[k]/float(a[k])-1)<num['peak_relative']
            near(p[kind+'_returns'],float(a[kind+'_returns']))
        assert abs(p['C_max_m']-float(a['C_max_mm'])/1000)<num['travel_m']
        matched.add((u,d))
        count+=1
    print(count,'H038 reference comparisons across',len(matched),'distinct inputs')
    # 24 regular phases at each speed, plus three available targeted phases.
    expected = {(u,d) for u in cfg['common_m_s'] for d in range(0,360,cfg['phase_step_deg'])}
    expected.update({(.80,85),(.93,85),(.93,91.5)})
    assert matched==expected, matched.symmetric_difference(expected)


def main(folder,out,parent):
    for path,sha in json.loads((folder/'primary/inputs.json').read_text())['sha256'].items():
        assert digest(ROOT/path)==sha
    records = read(folder/'replay.csv')
    replay = {a['run']:a for a in records}
    chosen = select(folder)
    assert [a['run'] for a in records]==[a['run'] for a in chosen], 'Replay selection mismatch'
    for a in chosen:
        b = replay[a['run']]
        assert a['kind']==b['kind'] and a['stop']==b['stop']
        near(2*float(b['step_s']),float(a['step_s']))
        if a['kind']=='C':
            check_reaction(a['reaction_N'],b['reaction_N'],a['run'])
        for k in ('peak_N','first_N','cycle_N'):
            assert abs(float(b[k])/float(a[k])-1)<num['peak_relative']
        assert float(b['travel_change_m'])<num['travel_m']
        assert float(b['max_event_change_s'])<num['event_s']
        assert float(b['energy_error'])<num['balance_relative']
    rows = [p for name in ('primary','local') for p in compare(folder,name,replay)]
    overlaps(rows,parent)
    seen = {}
    for p in rows:
        uid = key(p)
        if uid in seen:
            a=seen[uid]
            check_reaction(a['C_reaction_N'],p['C_reaction_N'],uid)
            for k in ('status','whole_label','first_label','cycle_label','az_label'):
                assert a[k]==p[k]
            for k in ('B_peak_N','C_peak_N'):
                assert abs(a[k]/p[k]-1)<num['peak_relative']
        seen[uid]=p
    print(len(seen),'unique inputs',Counter(p['status'] for p in seen.values()))
    print('Whole-window labels',Counter(p['whole_label'] for p in seen.values()))
    print('Acceleration labels',Counter(p['az_label'] for p in seen.values()))
    out.mkdir()
    write(out/'pairs.csv',rows)
    write(out/'summary.csv',list(summary(rows)))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--parent',type=Path)
    args=parser.parse_args()
    main(args.folder,args.out,args.parent)
