"""Separate grid probes for inconclusive or near-limit crossed pairs."""
import csv
import gzip
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory

from paired import CFG, instrument, mixed, rr, s


def rows(path):
    with gzip.open(path, 'rt') as stream:
        yield from csv.DictReader(stream)


def candidates(out):
    # The original mixed ramp has a separate study. Here repeat the two new ramps.
    pairs = {(r['task'], float(r['ramp_s']), r['mount']):r
             for r in rows(out / 'pairs.csv.gz')}
    for key, runs in groupby(rows(out/'runs.csv.gz'), lambda r:(r['task'],float(r['ramp_s']))):
        histories = defaultdict(list)
        for row in runs:
            histories[row['mount']].append(row)
        codes = []
        for m in CFG['mounts'][1:]:
            p = pairs[key + (m,)]
            if p['status'] != 'complete':
                codes.append(m+'_'+p['status'])
            else:
                a,b = histories[m][-2:]
                for field, limit in s.cfg['limits'].items():
                    diff = abs(float(b[field])-float(a[field]))
                    if abs(float(b[field])-limit) <= max(diff, CFG['bands'].get(field,0)):
                        codes.append(m+'_'+field)
        if codes:
            yield key, float(p['dt_s']), '|'.join(codes)


def follow_up(out):
    old = {(r['task'],float(r['ramp_s']),r['mount']):r for r in rows(out/'pairs.csv.gz')}
    for key, block in groupby(rows(out/'diagnostic.csv.gz'),lambda r:(r['task'],float(r['ramp_s']))):
        last = {r['mount']:r for r in block}
        flags = []
        for m in CFG['mounts'][1:]:
            r = last[m]
            if 'False' in (last['B']['gate'],r['gate']):
                flags.append(m+'_unresolved')
            elif old[key+(m,)]['status']=='complete':
                fit = s.eligible(dict(status=r['status'],**{k:float(r[k]) for k in s.cfg['limits']}))
                if str(fit)!=old[key+(m,)]['eligible']:
                    flags.append(m+'_changed')
        if flags:
            yield key,float(last['B']['dt_s']),'|'.join(flags)


def export(out,extra):
    assert __debug__
    selected = list(follow_up(out) if extra else candidates(out))
    xs = {x['task']:x for x in mixed()}
    assert len(set(k for k,_,_ in selected)) == len(selected)
    print(len(selected),'independent blocks',flush=True)
    bag = []
    with TemporaryDirectory() as temp, ThreadPoolExecutor(3) as pool:
        s.exe=Path(temp)/'solver'
        instrument.build(rr,s.exe)
        for dt in sorted({dt for _,dt,_ in selected},reverse=True):
            s.cfg['steps_s'] = [dt/2,dt/4]
            batch = [(dict(xs[t],ramp=u),why) for (t,u),step,why in selected if step==dt]
            for (x,why),(result,_) in zip(batch,pool.map(s.block,[x for x,_ in batch])):
                for row in result:
                    bag.append(dict(ramp_s=x['ramp'],selection=why,**row))
    assert len(bag)==8*len(selected)
    s.table(out/('extra.csv.gz' if extra else 'diagnostic.csv.gz'),bag)
    print(len(bag),'additional solves')


if __name__ == '__main__':
    assert sys.argv[2:] in ([],['--extra'])
    export(Path(sys.argv[1]),bool(sys.argv[2:]))
