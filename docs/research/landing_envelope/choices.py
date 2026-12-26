"""Check minimum-load decisions on both common levels, including runner-up gaps."""
import argparse
import csv
import gzip
from pathlib import Path
from collections import defaultdict, Counter


def choices(archive, out):
    inputs = defaultdict(list)
    attempts = set()
    with gzip.open(archive / 'pairs.csv.gz', 'rt') as stream:
        for row in csv.DictReader(stream):
            if row['study'] in ('regular', 'probe'):
                key = row['study'], row['arrival_id']
                inputs[key].append((row['mount'], row['p_previous'], row['p_id'], row['status']))
                attempts.update([row['p_previous'], row['p_id']])
    runs = {}
    for path in sorted(archive.glob('runs*.csv.gz')):
        with gzip.open(path, 'rt') as stream:
            for r in csv.DictReader(stream):
                uid = r['attempt_id']
                if uid in attempts:
                    ok = (float(r['P']) <= 200 and float(r['leg_mm']) <= 20 and
                          float(r['s_max_mm']) <= 25 and float(r['s_min_mm']) >= -20)
                    assert uid not in runs
                    runs[uid] = dict(P=float(r['P']), Q=float(r['Q']), relaxed=ok,
                                     eligible=ok and float(r['R_min']) >= 0)
    assert runs.keys() == attempts
    assert len(inputs) == 4080
    keys = set()
    counts = Counter()
    with (archive / 'tables/selection.csv').open() as table, out.open('x') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['study', 'arrival_id', 'filter', 'metric', 'choices', 'previous',
                         'accepted', 'gap_N', 'max_shift_N', 'same_choice', 'gap_exceeds_drift'])
        for selection in csv.DictReader(table):
            study, arrival, rule = [selection[k] for k in ('study', 'arrival_id', 'rule')]
            group = inputs[study, arrival]
            assert len(group) == 12
            assert (study, arrival, rule) not in keys
            keys.add((study, arrival, rule))
            if any(s != 'complete' for _, _, _, s in group):
                assert selection['selection_change'] == 'insufficient'
                continue
            for gate in (['all', rule] if rule == 'eligible' else [rule]):
                selected = [(m, a, b) for m, a, b, _ in group if gate == 'all' or runs[b][gate]]
                if gate != 'all':
                    assert all(runs[a][gate] == runs[b][gate] for m, a, b, _ in group)
                    assert len(selected) == int(selection['passing'])
                if not selected:
                    assert selection['selection_change'] == 'empty'
                    continue
                for k in ('Q', 'P'):
                    column = ('lowest_' if gate == 'all' else 'eligible_lowest_') + k
                    previous = min((runs[a][k], m) for m, a, b in selected)[1]
                    order = sorted((runs[b][k], m) for m, a, b in selected)
                    winner = order[0][1]
                    assert winner == selection[column]
                    shift = max(abs(runs[b][k] - runs[a][k]) for m, a, b in selected)
                    gap = order[1][0] - order[0][0] if len(order) > 1 else None
                    clear = gap > 2 * shift if gap is not None else None
                    counts[study, previous == winner, clear] += 1
                    writer.writerow([study, arrival, gate, k, len(selected), previous, winner,
                                     gap, shift, previous == winner, clear])
    assert len(keys) == 8160
    print('Study, identical winner, gap > twice maximum grid shift', counts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    choices(args.archive, args.out)
