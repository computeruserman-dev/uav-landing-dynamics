"""Targeted phase checks following the eight-phase H027 comparisons."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from batch import (bound_mount, cfg, model, num, read, run_one, settings,
                   write_table)


def reaction(job):
    key,params,deg = job
    with bound_mount(params,deg) as case:
        hist,_,stop = model.simulate(case,num['extra_s'],1)
        assert not stop
        def terms(p):
            return (model.mp*model.g, model.kp*p.u[3], case.cp*p.u[7])
        low = min(hist,key=lambda p:sum(terms(p)))
        pre,spring,damper = terms(low)
        return dict(mount=key,phase_deg=deg,step_s=num['extra_s'],
                    time_s=low.t-hist[0].t,preload_N=pre,spring_N=spring,
                    damper_N=damper,minimum_N=sum(terms(low)),airframe_N=low.force,
                    stroke_m=low.u[3],stroke_rate_m_s=low.u[7],min_gap_m=min(low.gaps))


def main(folder,workers):
    mounts = settings()
    original = {(r['mount'],int(r['phase_deg']),float(r['step_s'])):r
                for r in read(folder/'runs.csv')}
    targets = [('C15D10',45),('C15D10',135),('C20D10',180),('C20D10',315)]
    phases = [(key,mounts[key],d) for key,start in targets for d in range(start+5,start+45,5)]
    checks = [(key,mounts[key],deg) for key in ('C10D10','C10D25','C15D10')
              for deg in cfg['phase_deg']]
    records=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        detail = list(pool.map(reaction,checks))
        for r in detail:
            values = [float(original[r['mount'],r['phase_deg'],num[k]]['min_mount_N'])
                      for k in ('medium_s','fine_s')]
            r['medium_N'],r['fine_N']=values
            r['same_sign']=len({x<0 for x in values+[r['minimum_N']]})==1
        print('Reaction checks:',len(detail),flush=True)
        for res in pool.map(run_one,phases):
            a,b=res['rows'][-2:]
            gate=res['checks'][-1]
            row=dict(**res['fields'],**gate,status=b['status'],recontacts=b['recontacts'],
                     previous_min_N=a['min_mount_N'],minimum_N=b['min_mount_N'],
                     same_sign=(a['min_mount_N']<0)==(b['min_mount_N']<0),
                     peak_N=b['peak_N'],energy_error=b['energy_error'],
                     repeat_m=b['repeat_m'],repeat_m_s=b['repeat_m_s'])
            records.append(row)
            if not gate['passed'] or not row['same_sign']:
                print('Unresolved:',row,flush=True)
    write_table(folder/'reaction.csv',detail)
    write_table(folder/'phase_checks.csv',records)
    print('Phase checks:',len(records))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    main(args.folder,args.workers)
