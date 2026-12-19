"""Post-screen finite-rotation diagnostics. Preserve the original pair classifications."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import json
from pathlib import Path
import sys
import tempfile

import geometry
import instrument
import sample as s


OBSERVATIONS = ('turn_count turn_s turn_foot turn_gap_m unconfirmed_count '
                'last_release_s next_strike_s strike_foot observed_open').split()


def diagnose(source):
    """Observe the first occurrence of each unresolved flag without changing the guards."""
    source = geometry.geometry(source)
    changes = [
        ('constexpr double missing=-1e90;', '''
    constexpr double missing=-1e90;
    double turns=0,turnTime=missing,turnFoot=missing,turnGap=missing;
    double unconfirmed=0,lift=missing,strike=missing,footAtReturn=missing,observed=missing;'''),
        ('                        unresolved=true;', '''
                    {
                        if(++turns==1){
                            turnTime=t-dt+dt*(l+r)/2;
                            turnFoot=i+1;
                            turnGap=valueAtTurn;
                        }
                        unresolved=true;
                    }'''),
        ('if(!open || when-left<=1e-8) unresolved=true;', '''
                    if(!open || when-left<=1e-8){
                        if(++unconfirmed==1){
                            lift=left;
                            strike=when;
                            footAtReturn=sign;
                            observed=open;
                        }
                        unresolved=true;
                    }'''),
        ('    printf("\\n");', '''
    for(double v:{turns,turnTime,turnFoot,turnGap,unconfirmed,lift,strike,footAtReturn,observed})
        print(v);
    printf("\\n");''')]
    for old, new in changes:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    return source


def read(path):
    with gzip.open(path, 'rt', newline='') as file:
        yield from csv.DictReader(file)


def write(path, rows):
    with path.open('x', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def selection(folder):
    """Recover each affected task once, including its other mounts and both saved grids."""
    pending = [(r['task'], r['mount']) for r in read(folder/'pairs.csv.gz')
               if r['status'] == 'numerical']
    names = {t for t, _ in pending}
    assert len(pending) == len(set(pending)) == 32 and len(names) == 12
    tasks = {}
    for row in read(folder/'tasks.csv.gz'):
        t = row['task']
        if t in names:
            x = s.inputs('mixed', int(t.split('_')[-1]))
            assert row == {k: '' if v is None else str(v) for k, v in x.items()}
            assert t not in tasks
            tasks[t] = x
    assert set(tasks) == names
    saved = {}
    for r in read(folder/'runs.csv.gz'):
        dt = float(r['dt_s'])
        if r['task'] in names and dt in s.cfg['steps_s'][-2:]:
            key = r['task'], r['mount'], dt
            assert key not in saved
            saved[key] = r
    assert len(saved) == 2*len(tasks)*len(s.mounts)
    return tasks, pending, saved


def run(x, mount, saved):
    dt = s.cfg['steps_s'][-1]
    old = saved[x['task'], mount, s.cfg['steps_s'][-2]]
    # The first diagnostic gate uses the archived 125 microsecond predecessor.
    prior = dict(status=old['status'], first_feet=old['first_feet'] or None)
    for k in s.rr.KEYS:
        if k not in OBSERVATIONS:
            prior[k] = float(old[k]) if old[k] else None
    previous = prior, json.loads(old['events'])
    rows = []
    for step in (dt, dt/2, dt/4):
        current = s.solve(x, step, mount)
        r, events, _ = current
        if r['status'] != 'complete':
            for k in instrument.ANGLES:
                r[k] = None
        gate = s.valid(previous, current)
        record = dict(task=x['task'], mount=mount, dt_s=step, gate=gate,
                      events=json.dumps(events, separators=(',', ':')), **r)
        if step == dt:
            archived = saved[x['task'], mount, step]
            assert archived == {k: '' if v is None else str(v) for k, v in record.items()
                                if k not in OBSERVATIONS}, (x['task'], mount)
        rows.append(record)
        previous = current
    return rows


def comparison(pending, histories):
    for t, m in pending:
        b, c = histories[t, 'B'], histories[t, m]
        assert not (b[0]['gate'] and c[0]['gate'])
        ok = all(a[-1]['gate'] and a[-1]['status'] == 'complete' for a in (b, c))
        old = new = None
        if ok:
            old, new = [100*(1-y['peak_N']/x['peak_N']) for x, y in zip(b[1:], c[1:])]
        yield dict(task=t, mount=m, original_status='numerical', B_gate=b[-1]['gate'],
                   C_gate=c[-1]['gate'], diagnostic_status='complete' if ok else 'numerical',
                   previous_pct=old, reduction_pct=new)


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    ap = argparse.ArgumentParser()
    ap.add_argument('source', type=Path)
    ap.add_argument('archive', type=Path)
    ap.add_argument('out', type=Path)
    args = ap.parse_args()
    sys.path.insert(0, str(args.source.resolve()/'simulation/rail_random'))
    import random_rail as rr
    s.rr = rr
    tasks, pending, saved = selection(args.archive/'geometry')
    jobs = [(t, m) for t in sorted(tasks) for m in s.mounts]
    args.out.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        s.exe = Path(tmp)/'finite'
        instrument.build(rr, s.exe, diagnose)
        rr.KEYS.extend(OBSERVATIONS)
        with ThreadPoolExecutor(3) as pool:
            results = pool.map(lambda key: run(tasks[key[0]], key[1], saved), jobs)
            histories = dict(zip(jobs, results))
    runs = [r for rows in histories.values() for r in rows]
    pairs = list(comparison(pending, histories))
    write(args.out/'runs.csv', runs)
    write(args.out/'pairs.csv', pairs)
    print(len(runs), 'runs,', len(pairs), 'originally unresolved pairs,',
          sum(p['diagnostic_status'] == 'complete' for p in pairs), 'pass both fine grids')


if __name__ == '__main__':
    main()
