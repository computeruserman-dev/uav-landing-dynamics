"""H031 targeted recontact and first touching time checks."""
import argparse
from collections import defaultdict
from math import ceil
from pathlib import Path
from audit import main,model,transfer,read,num,write_table,tag
from frequency import metrics


def order(events):
    return [pairs for t,pairs in metrics.sequence(events)]


def inspect(task,archive):
    g,f,d,k=task
    name=tag(g,f,d,k)
    lo,hi=(.23,.27) if k=='C' else (1.26,1.32)
    rows=[]
    with transfer.resolution(f) as steps,main.excitation(g,f):
        case=main.landing(k,d)
        for dt in steps[2:]:
            hist,initial,stop=model.simulate(case,dt,ceil(2*f))
            events,flights,warnings=metrics.crossings(case,hist,initial)
            assert not stop and not warnings and order(events)==order(archive[name])
            delta=max(abs(a['elapsed_s']-b['elapsed_s']) for a,b in zip(events,archive[name]))
            assert delta<num['event_s']
            start=hist[0].t
            t,gap=max(((p.t-start,min(p.gaps)) for p in hist if lo<=p.t-start<=hi),key=lambda p:p[1])
            active=[(s,e) for s,e in flights if lo<s<e<hi]
            assert abs(gap)>num['open_m'] and (gap>0)==bool(active) and len(active)<=1
            rows.append(dict(run=name,step_s=dt,window_start_s=lo,window_end_s=hi,
                             recontacts=len(flights),max_min_gap_um=gap*1e6,at_s=t,
                             open_ms=1000*sum(e-s for s,e in active),max_event_change_us=delta*1e6))
    return rows


def onset(g,f,d,k,archive):
    name=tag(g,f,d,k)
    with transfer.resolution(f),main.excitation(g,f):
        case=main.landing(k,d)
        tc,u,initial=case.approach()
        hist=[case.evaluate(tc,u,True)]
        for _ in range(60):
            hist.append(model.advance(case,hist[-1],1e-6,12))
        events,flights,warnings=metrics.crossings(case,hist,initial)
        assert not flights and not warnings
        assert len(events)==4 and all(e['event']=='strike' for e in events)
        assert order(events)==order(archive[name][:4])
        span=events[-1]['elapsed_s']
        assert span>num['tie_s']
        return dict(run=name,first_feet=''.join(str(i+1) for i in initial),
                    span_us=span*1e6,retained_us=archive[name][3]['elapsed_s']*1e6,
                    difference_ns=(span-archive[name][3]['elapsed_s'])*1e9,
                    warning='|'.join(sorted(warnings)))


def run(folder,out):
    archive=defaultdict(list)
    for f in (folder,folder/'additional'):
        for e in read(f/'events.csv'):
            archive[e['run']].append(dict(foot=int(e['foot']),event=e['event'],elapsed_s=float(e['elapsed_s'])))
    tasks=[('M',2.5,d,'C') for d in (0,225,270,315)]
    tasks.extend((g,1.125,d,'B') for g in 'HR' for d in (180,225,270))
    checks=[row for task in tasks for row in inspect(task,archive)]
    starts=[onset(g,f,d,k,archive) for g,f,d in main.jobs()+transfer.jobs(transfer.scan()[1])
            if g=='R' for k in 'BC']
    assert len(starts)==128
    write_table(out/'recontact_check.csv',checks)
    write_table(out/'onset_check.csv',starts)
    print('Events matched',len(checks),'timing checks',len(starts))
    print('Smallest span in us',min(x['span_us'] for x in starts))
    print('Maximum discrepancy in ns',max(abs(x['difference_ns']) for x in starts))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    run(args.folder,args.output)
