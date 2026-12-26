"""Reconstruct the H079 thesis, verify both editions and compare the shipped pages."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from paper.mount_selection_loss.verify import MASTERS, build, check, run


def prepare(work):
    baseline = work / 'baseline'
    run(ROOT, sys.executable, '-B', 'paper/mount_selection_loss/verify.py', baseline)
    tree = work / 'source'
    (baseline / 'source').rename(tree)
    check(tree, 'paper/thesis/SHA256SUMS')
    for folder in ('data', 'docs/research', 'pics', 'simulation'):
        study = Path(folder) / HERE.name
        shutil.copytree(ROOT / study, tree / study)
    check(tree / 'data' / HERE.name, 'SHA256SUMS')
    run(tree, 'patch', '-p1', '-F', '0', '-t', '-i', HERE / 'h078.patch')
    source = tree / 'paper/thesis'
    shutil.copyfile(HERE / 'range_claims.py', source / 'range_claims.py')
    run(source, sys.executable, '-B', '-c',
        "import claims\n(claims.HERE/'findings.tex').write_text(claims.generate().output()[1])")
    run(tree, sys.executable, '-B', 'paper/thesis/check_evidence.py')
    return tree


def compare_delivery(tree, work):
    # The historical build routine runs the patched checks on both fresh builds.
    bundle = build(tree, work)
    shipped = work / 'shipped'
    shipped.mkdir()
    for master in MASTERS:
        for suffix in ('.aux', '.log'):
            shutil.copyfile(work / 'checkout' / (master + suffix), shipped / (master + suffix))
        shutil.copyfile(HERE / (master + '.pdf'), shipped / (master + '.pdf'))
    run(tree, sys.executable, '-B', 'paper/thesis/check_build.py',
        work / 'checkout', shipped, HERE / bundle.name)


def edition(tree):
    # Update only the isolated working copy after comparing the delivery.
    source = tree / 'paper/thesis'
    for name in ('uav_landing.pdf', 'technical_supplement.pdf', 'uav_landing_sources.zip'):
        shutil.copyfile(HERE / name, source / name)
    manifest = source / 'SHA256SUMS'
    files = {row.split('  ', 1)[1] for row in manifest.read_text().splitlines()}
    files.add('paper/thesis/range_claims.py')
    files.update(str(p.relative_to(tree)) for p in (tree / 'pics' / HERE.name).glob('*.pdf'))
    register = Path('docs/research') / HERE.name / 'claims.csv'
    files.add(str(register))
    with (tree / register).open(newline='') as stream:
        files.update(row['source_file'] for row in csv.DictReader(stream))
    manifest.write_text(''.join(f'{sha256((tree / name).read_bytes()).hexdigest()}  {name}\n'
                                for name in sorted(files)))
    check(tree, 'paper/thesis/SHA256SUMS')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new workspace path outside the project')
    target = parser.parse_args().output.resolve()
    if target == ROOT or ROOT in target.parents:
        parser.error('Use a new directory outside the project.')
    target.mkdir()
    check(ROOT, 'paper/speed_range_selection/SHA256SUMS')
    run(ROOT, sys.executable, '-B', 'simulation/speed_range_selection/verify.py')
    run(ROOT, sys.executable, '-B', 'pics/speed_range_selection/verify.py')
    checkout = prepare(target)
    compare_delivery(checkout, target)
    edition(checkout)
    print('H079 checked against H078, the independent ranking, both builds and the delivery.')
