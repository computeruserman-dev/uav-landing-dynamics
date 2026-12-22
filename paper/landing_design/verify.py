"""Rebuild the H079 baseline, apply the design revision and compare local, portable and shipped pages."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from PIL import Image
from pypdf import PdfReader
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from paper.mount_selection_loss.verify import MASTERS, build, check, run


def check_approaches():
    # Both originals must survive typesetting at native resolution and in reading order.
    figures = ROOT / 'pics' / HERE.name
    source, = PdfReader(figures / 'approaches.pdf').pages
    first = PdfReader(HERE / 'uav_landing.pdf').pages[0]
    for page in (source, first):
        train, ship = page.images
        for body, filename in ((train, 'train_approach.png'), (ship, 'ship_approach.png')):
            with Image.open(figures / filename) as original:
                assert body.image.size == original.size == (1448, 1086)
                assert body.image.mode == original.mode == 'RGB'
                assert body.image.tobytes() == original.tobytes(), filename
    assert source.extract_text().split() == ['(a)', '(b)']
    print('Verified both source images against the two-panel PDF and thesis page 1.')


def check_resolutions(tree):
    counts = [11, 7, 9, 7, 10, 8, 6, 10, 9, 8, 9, 7, 9, 8, 9, 7]
    ids = [f'{page:02d}.{n:02d}' for page, count in enumerate(counts, 1)
           for n in range(1, count + 1)]
    with (tree / 'docs/research/landing_design/review_resolution.csv').open(newline='') as f:
        records = list(csv.DictReader(f))
    assert [r['id'] for r in records] == ids
    assert Counter(r['category'] for r in records) == Counter(B=25, M=31, R=48, T=30)
    for r in records:
        assert r['status'] in {'rewritten', 'merged', 'moved', 'removed', 'retained'}
        assert (tree / r['source_file']).is_file()
        assert all(value.strip() and value.lower() not in {'pending', 'todo', 'tbd'} for value in r.values())
    print('Review records', Counter(r['status'] for r in records))


def prepare(work):
    baseline = work / 'baseline'
    run(ROOT, sys.executable, '-B', 'paper/speed_range_selection/verify.py', baseline)
    tree = work / 'source'
    (baseline / 'source').rename(tree)
    check(tree, 'paper/thesis/SHA256SUMS')
    for folder in ('docs/research', 'pics', 'data'):
        study = Path(folder) / HERE.name
        shutil.copytree(ROOT / study, tree / study)
    source = tree / 'paper/thesis'
    assert sha256((source / 'uav_landing.pdf').read_bytes()).hexdigest() == (
        '48fe72fd4a74222f02528d754f167bfacdfbcaefee587e54dd971fa3a6bb0694')
    # The three state equations now precede the transfer equations in the appendix.
    (source / 'contact_state.tex').rename(source / 'mechanisms.tex')
    run(tree, 'patch', '-p1', '-F', '0', '-t', '-i', HERE / 'h079.patch')
    run(tree, 'patch', '-p1', '-F', '0', '-t', '-i', HERE / 'h082.patch')
    run(tree, 'patch', '-p1', '-F', '0', '-t', '-i', HERE / 'h083.patch')
    shutil.copyfile(HERE / 'design_claims.py', source / 'design_claims.py')
    # Replace only the isolated source asset after checking H079 and the three replacement plates.
    diagrams = tree / 'pics' / HERE.name
    collection = tree / 'pics/thesis/landing_schematics.pdf'
    run(tree, sys.executable, '-B', diagrams / 'schematics.py', collection)
    shutil.copyfile(diagrams / collection.name, collection)
    check_resolutions(tree)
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
    files.remove('paper/thesis/contact_state.tex')
    files.update(['paper/thesis/mechanisms.tex', 'paper/thesis/design_claims.py',
                  'docs/research/landing_design/review_resolution.csv'])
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
    check(ROOT, 'paper/landing_design/SHA256SUMS')
    run(ROOT, sys.executable, '-B', 'pics/landing_design/verify.py')
    check_approaches()
    run(ROOT, sys.executable, '-B', 'docs/research/landing_design/check_selection.py')
    checkout = prepare(target)
    compare_delivery(checkout, target)
    edition(checkout)
    print('H084 manuscript verified against the archived evidence, both builds and the delivery.')
