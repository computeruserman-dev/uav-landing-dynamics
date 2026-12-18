"""Check H029 local brackets, the marginal reaction and the common-step B/C reruns."""
from collections import defaultdict
from audit import ROOT, batch, cfg, model, near, num, phases, read, speeds, tag
from sweep import speed_binding
import argparse
from pathlib import Path


def small_reaction(row):
    v,d,k=float(row['speed_m_s']),int(row['phase_deg']),row['mount']
    with speed_binding(v),batch.bound_mount(batch.settings()[k],d) as case:
        hist,_,stop=model.simulate(case,num['extra_s']/4,1)
        assert not stop
        force=[model.mp*model.g+model.kp*p.u[3]+case.cp*p.u[7] for p in hist]
        i=force.index(min(force))
        assert 0<i<len(force)-1
        a,b,c=force[i-1:i+2]
        # Vertex of the three-point quadratic in the uniform sample index.
        shift=0.5*(a-c)/(a-2*b+c)
        assert abs(shift)<=0.5
        vertex=b+(c-a)*shift/4
        y=float(row['min_R_N'])
        assert abs(vertex-y)<abs(vertex) and (vertex<0)==(y<0)
        print(row['run'],'0.03125 ms local minimum',vertex,'N')


def verify(folder):
    flight=read(folder/'short_flight.csv')
    assert len(flight)==6
    for i,x in enumerate(flight):
        k='B' if i<3 else 'C25D10'
        assert x['run']==tag(1.5,k,270)
        assert int(x['recontacts'])==(10 if i<3 else 5)
        near(x['step_s'],num['fine_s']/2**(i%3))
        near(x['shortest_open_s'],float(x['return_s'])-float(x['release_s']))
        if i>=3:
            near(x['eta_whole'],float(x['peak_N'])/float(flight[i-3]['peak_N']))
            assert float(x['eta_whole'])<1-num['ratio_guard']
        if i%3:
            assert float(x['change_event_s'])<num['event_s']
        for k,lim in [('energy_error','balance_relative'),('repeat_m','repeat_m'),('repeat_m_s','repeat_m_s')]:
            assert float(x[k])<=num[lim]
    original=[x for x in read(folder/'runs.csv') if x['run']==flight[3]['run']]
    assert [int(x['recontacts']) for x in original]==[4,5,5]
    assert original[0]['status']=='unresolved_tip_extremum'
    for i,row in enumerate(original[1:]):
        near(row['peak_N'],flight[i+3]['peak_N'])
    pairs={r['run']:r for r in read(folder/'pairs.csv')}
    search=read(folder/'search.csv')
    trials={r['run']:r for r in search}
    ends=read(folder/'brackets.csv')
    final={r['run']:r for r in ends}
    assert len(trials)==len(search) and len(ends)==len(final)==64
    used=set()
    groups=defaultdict(list)
    for k in batch.settings():
        for d in phases:
            for left,right in zip(speeds,speeds[1:]):
                left_r,right_r=[pairs[tag(v,k,d)] for v in (left,right)]
                if left_r['negative_R']==right_r['negative_R']:
                    continue
                assert float(left_r['min_R_N'])>0>float(right_r['min_R_N'])
                lo,hi=round(100*left),round(100*right)
                while hi-lo>1:
                    mid=(lo+hi)//2
                    t=tag(mid/100,k,d)
                    used.add(t)
                    x=trials[t]
                    near(x['speed_m_s'],mid/100)
                    assert not x['stop']
                    if float(x['min_R_N'])<0:
                        hi=mid
                    else:
                        lo=mid
                groups[k].append((lo,hi))
                for v in (lo,hi):
                    t=tag(v/100,k,d)
                    x=final[t]
                    assert x['verified']==x['passed']==x['sequence_same']=='True'
                    assert x['outcome']=='complete'
                    near(x['speed_m_s'],v/100)
                    for col,limit in [('event_change_s','event_s'),('load_change','peak_relative'),
                                      ('travel_change_m','travel_m'),('energy_error','balance_relative'),
                                      ('repeat_m','repeat_m'),('repeat_m_s','repeat_m_s')]:
                        assert float(x[col])<=num[limit]
                    y=float(x['min_R_N'])
                    assert (y<0)==(v==hi)
                    err=max(abs(y-float(x[col])) for col in ('previous_R_N','early_R_N'))
                    near(err,x['R_change_N'])
                    assert abs(y)>err
                    if t in trials:
                        near(x['early_R_N'],trials[t]['min_R_N'])
                    else:
                        near(y,pairs[t]['min_R_N'])
                    if abs(y)<0.01:
                        small_reaction(x)
    assert used==trials.keys() and len(groups)==4 and all(len(g)==8 for g in groups.values())
    for key,g in groups.items():
        print(key,'endpoint range across eight local brackets',min(g)[0]/100,max(g)[1]/100)
    print('Verified common-step repeats,',len(used),'search trials and',len(ends),'endpoint histories.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    verify(parser.parse_args().folder)
