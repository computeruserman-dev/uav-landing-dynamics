"""Audit the H038 simulation archive and generate ratios only after paired gates."""
from collections import defaultdict, Counter
import hashlib
import json
from math import cos, sin, pi, radians, isclose
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'simulation/heave_speed'))
from sweep import read, write, cfg, m, num, jobs
import refine
from replay import replay_cycles, selected


def near(x,y,atol=1e-9):
    assert isclose(float(x),float(y),rel_tol=1e-10,abs_tol=atol),(x,y)


def key(r):
    return r['stage'], r['family'], float(r['speed_m_s']), float(r['phase_deg'])


def events(r):
    return [float(t) for t in r['switches_s'].split('|') if t]


def history(r):
    _, f, u, d = key(r)
    def get(s):
        return float(r[s])
    w = cfg['omega_rad_s'][f]
    t = get('contact_s')
    angle = radians(d)+w*t
    h = (1+2j*.25*w/m.wp)/(1-(w/m.wp)**2+2j*.25*w/m.wp) if r['kind']=='C' else 1
    surface = h*complex(cos(angle),sin(angle))
    assert abs(h)*u<1
    near(-t, u/w*surface.real)
    near(get('closing_m_s'),1-u*surface.imag)
    assert get('closing_m_s')>0
    near(get('az_m_s2'),get('peak_N')/m.m-m.g)
    near(get('foot_N'),get('peak_N')/4)
    near(w*get('step_s')*cfg['steps_per_cycle'][f]*2**(int(r['level'])-1),2*pi)
    times = events(r)
    end = get('elapsed_s')
    assert all(a<b for a,b in zip([0]+times,times+[end]))
    assert 0<get('first_s')<=(times[0] if times else end)
    assert 0<get('peak_s')<=end and sum(t<=get('peak_s') for t in times)%2==0
    assert len(times)//2==get('returns')
    assert get('episode')==1+sum(t<=get('peak_s') for t in times[1::2])
    assert 0<get('cycle_N')<=get('first_N')<=get('peak_N')
    if times:
        near(max(get('first_N'),get('later_N')),get('peak_N'))
    else:
        near(get('first_N'),get('cycle_N'))
    if r['status']=='unresolved':
        return
    assert get('error_J')<num['balance_relative']*.5*m.m
    assert get('uncertain')==0
    if r['stop']:
        assert r['status']=='stop' and not r['dq_m']
        if r['stop']=='gear':
            near(get('gear_m'),m.limit)
        else:
            assert r['stop']=='compression'
            near(get('end_stroke_m'),m.pad['compression_m'])
            assert get('end_rate_m_s')>0
    else:
        assert r['status']=='complete' and get('tail_gap_m')<0
        near(w*get('elapsed_s'),2*pi*cfg['cycles'][f]*int(r['horizon']))
        assert get('dq_m')<num['repeat_m'] and get('dv_m_s')<num['repeat_m_s']
        assert get('gear_m')<m.limit and get('max_m')<m.pad['compression_m']
        assert get('min_m')>-m.pad['extension_m']


def compare(b,c,k):
    return 100*(1-float(c[k])/float(b[k]))


def check(folder, expected):
    groups = defaultdict(list)
    for r in read(folder/'runs.csv'):
        history(r)
        groups[key(r)].append(r)
    assert list(groups)==expected
    checks = read(folder/'refinement.csv')
    gates = {(key(g),g['kind'],g['horizon'],g['level']):g for g in checks}
    assert len(gates)==len(checks)==sum(len(rows)-2 for rows in groups.values())
    pairs = []
    for j, rows in groups.items():
        x,y,b,c = rows[-4:]
        assert [r['kind'] for r in (x,y,b,c)]==list('BCBC')
        assert b['level']==c['level'] and x['level']==y['level']
        assert int(x['level'])+1==int(b['level'])
        assert len({r['horizon'] for r in (x,y,b,c)})==1
        for a,z in ((x,b),(y,c)):
            g = gates[j,z['kind'],z['horizon'],z['level']]
            assert g['passed']=='True' and a['status']==z['status'] and a['stop']==z['stop']
            assert z['status'] in ('complete','stop') and a['episode']==z['episode']
            assert len(events(a))==len(events(z))
            assert abs(float(a['elapsed_s'])-float(z['elapsed_s']))<=num['event_s']
            assert all(abs(t-u)<num['event_s'] for t,u in zip(events(a),events(z)))
            for k in ('peak_N','first_N','cycle_N'):
                assert abs(float(a[k])/float(z[k])-1)<num['peak_relative']
            for k in ('gear_m','min_m','max_m'):
                assert abs(float(a[k])-float(z[k]))<num['travel_m']
        status = ('both' if b['stop'] and c['stop'] else 'B' if b['stop']
                  else 'C' if c['stop'] else 'complete')
        p = dict(stage=j[0],family=j[1],speed_m_s=j[2],phase_deg=j[3],level=b['level'],
                 status=status,first_pct=None,whole_pct=None,az_pct=None,grid_delta_pp=None,
                 first_label='',whole_label='')
        for r in (b,c):
            for k in ('closing_m_s','first_N','peak_N','peak_s','episode','returns','az_m_s2'):
                p[r['kind']+'_'+k] = float(r[k])
            p[r['kind']+'_gear_mm'] = 1000*float(r['gear_m'])
        p.update(C_min_mm=1000*float(c['min_m']),C_max_mm=1000*float(c['max_m']),
                 C_min_reaction_N=float(c['reaction_N']))
        for r in (b,c):
            p[r['kind']+'_first_window'] = 'release' if events(r) else 'cycle'
            p[r['kind']+'_cycle_N'] = float(r['cycle_N'])
        p.update(cycle_pct=None,cycle_label='')
        if status=='complete':
            for k,label in [('first_N','first'),('peak_N','whole'),('cycle_N','cycle')]:
                a,z = compare(x,y,k),compare(b,c,k)
                guard = 100*num['ratio_guard']
                p[label+'_pct'] = z
                p[label+'_label'] = ('lower' if min(a,z)>guard else 'higher' if max(a,z)<-guard
                                     else 'undecided')
            p['az_pct'] = compare(b,c,'az_m_s2')
            p['grid_delta_pp'] = abs(compare(x,y,'peak_N')-p['whole_pct'])
        pairs.append(p)
    return pairs


def summarize(pairs):
    bins = defaultdict(list)
    for p in pairs:
        if p['stage'] in ('reference','main'):
            bins[key(p)[:3]].append(p)
    result = []
    for (stage,f,u),rows in bins.items():
        good = [p for p in rows if p['status']=='complete']
        count = Counter(p['status'] for p in rows)
        s = dict(stage=stage,family=f,speed_m_s=u,total=len(rows),complete=len(good),
                 B_only_stop=count['B'],C_only_stop=count['C'],both_stop=count['both'],
                 lower=sum(p['whole_label']=='lower' for p in good),
                 B_later_episode=sum(p['B_episode']>1 for p in good),
                 C_later_episode=sum(p['C_episode']>1 for p in good),
                 C_tension=sum(p['C_min_reaction_N']<0 for p in good))
        for name,fn in [('low',min),('high',max)]:
            point = fn(good,key=lambda p:p['whole_pct']) if len(good)==len(rows) else None
            s[name+'_pct'] = point['whole_pct'] if point else None
            s[name+'_deg'] = point['phase_deg'] if point else None
        result.append(s)
    return result


def check_replays(folder):
    """Match each pilot record to the corresponding retained heave integration."""
    def identity(row):
        return key(row)+(row['kind'],)
    rows = read(folder/'replay.csv')
    expected = {identity(r):r for r in selected(folder)}
    assert len(rows)==len(expected)==32 and {identity(r) for r in rows}==set(expected)
    for r in rows:
        ref = expected[identity(r)]
        assert r['stop']==ref['stop']
        near(2*float(r['step_s']), ref['step_s'], 1e-12)
        end = float(r['end_s'])
        if ref['stop']:
            assert abs(end-float(ref['elapsed_s']))<num['event_s']
            near(r['margin_m'],0)
        else:
            near(end,replay_cycles(ref)*2*pi/cfg['omega_rad_s'][r['family']])
            assert float(r['margin_m'])>0
        assert float(ref['peak_s'])<=end+1e-9
        if r['kind']=='C':
            assert float(ref['stroke_peak_s'])<=end+1e-9
        assert int(r['returns'])==sum(t<=end+1e-9 for t in events(ref))//2
        change = abs(float(r['peak_N'])/float(ref['peak_N'])-1)
        near(r['peak_change'],change,1e-11)
        assert 0<=float(r['peak_change'])<num['peak_relative'] and change<num['peak_relative']
        travel = max(abs(float(r[k])-float(ref[k])) for k in ('gear_m','max_m'))
        assert travel<num['travel_m']
        if not ref['stop']:
            assert float(r['margin_m'])>travel
        assert 0<=float(r['max_event_change_s'])<num['event_s']
        # metrics.energy_error already divides by initial kinetic energy.
        assert 0<=float(r['energy_error'])<num['balance_relative']


def main(folder, out, previous=None):
    for p,h in json.loads((folder/'inputs.json').read_text())['sha256'].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
    screen, grid = jobs()
    recorded = read(folder/'screen.csv')
    assert len(screen)==len(recorded)
    for x,y in zip(screen,recorded):
        for k,v in x.items():
            if isinstance(v,str):
                assert y[k]==v
            else:
                near(y[k],v)
    pairs = check(folder,grid)
    extra = check(folder/'extra',refine.jobs())
    approach = read(folder/'focus/approach.csv')
    focus = check(folder/'focus',[('focus','V',.938,float(a['phase_deg'])) for a in approach])
    assert len(focus)==18
    for i,(a,p) in enumerate(zip(approach,focus)):
        near(a['C_surface_deg'],82+i)
        near(a['C_closing_m_s'],p['C_closing_m_s'])
        near(float(a['slope'])*p['C_closing_m_s'],1)
        assert abs(float(a['finite_diff'])/float(a['slope'])-1)<1e-5
        near(float(a['C_base_deg']),float(a['phase_deg'])+450*float(a['C_contact_s']))
    extra.extend(focus)
    if previous:
        assert hashlib.sha256(previous.read_bytes()).hexdigest()==cfg['regression_sha256']
        old = {(r['family'],float(r['phase_deg'])):r for r in read(previous)}
        for p in pairs:
            if p['stage']!='reference':
                continue
            q = old[p['family'],p['phase_deg']]
            for k in ('B_peak_N','C_peak_N','B_returns','C_returns','B_gear_mm','C_gear_mm'):
                near(p[k],q[k],1e-7)
            near(p['C_max_mm'],q['max_mm'],1e-7)
        print('Verified 16 pinned H037 pairs.')
    seen = {}
    for p in pairs+extra:
        ident = key(p)[1:]
        if ident in seen:
            q = seen[ident]
            for k in ('status','whole_label','first_label','cycle_label','B_first_window',
                      'C_first_window','B_returns','C_returns'):
                assert p[k]==q[k],(ident,k)
            for k in ('B_peak_N','C_peak_N'):
                assert abs(p[k]/q[k]-1) < num['peak_relative']
        seen[ident] = p
    print('Distinct inputs by status',dict(Counter(p['status'] for p in seen.values())))
    check_replays(folder)
    out.mkdir()
    write(out/'pairs.csv',pairs)
    write(out/'additional.csv',extra)
    write(out/'summary.csv',summarize(pairs))
    print(len(pairs), 'reference and main pairs,',len(extra),'follow-up pairs.')
    print('Unique inputs',len({key(p)[1:] for p in pairs+extra}))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    main(*map(Path,sys.argv[1:]))
