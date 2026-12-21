"""Apply the text changes to an isolated H076 copy and check both editions."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import csv
import shutil
import subprocess
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = '69ef222737423fbd46cee9e8a9b8d4e96c9fd114'
INPUT = '4d4a5d8c3adaa066c9e15a88d3f7d8e9291d36b7fc73983f278b48aa97c327d7'
MASTERS = ('uav_landing', 'technical_supplement')


def run(directory, *args, **kwargs):
    subprocess.run(args, cwd=directory, check=True, **kwargs)


def check(root, rel):
    items = (root / rel).read_text().splitlines()
    for row in items:
        expected, name = row.split('  ', 1)
        assert sha256((root / name).read_bytes()).hexdigest() == expected, name
    print(f'Checked {len(items)} entries in {rel}')


def copy(work):
    tree = work / 'source'
    tree.mkdir()
    with (work / 'input.tar').open('xb') as output:
        run(ROOT, 'git', 'archive', BASE, 'paper', 'docs', 'pics', 'config', 'simulation', 'data', 'reference_papers',
            stdout=output)
    run(tree, 'tar', '-xf', work / 'input.tar')
    assert sha256((tree / 'paper/thesis/uav_landing.pdf').read_bytes()).hexdigest() == INPUT
    check(tree, 'paper/thesis/SHA256SUMS')
    return tree


def prepare(work):
    tree = copy(work)
    py = sys.executable
    run(tree, py, '-B', 'paper/thesis/check_evidence.py')
    for folder in ('data', 'docs/research', 'config', 'pics', 'simulation'):
        study = Path(folder) / 'landing_envelope'
        shutil.copytree(ROOT / study, tree / study)
    check(tree / 'data/landing_envelope', 'SHA256SUMS')
    run(tree, 'patch', '-p1', '-F', '0', '-t', '-i', HERE / 'h076.patch')
    run(tree, py, '-B', 'paper/thesis/check_evidence.py')
    return tree


def build(tree, work):
    py = sys.executable
    bundle = work / 'uav_landing_sources.zip'
    run(tree, py, '-B', 'paper/thesis/package.py', bundle)
    portable = work / 'portable'
    with ZipFile(bundle) as z:
        z.extractall(portable)
    check(portable, 'SHA256SUMS')
    for source, target in ((tree / 'paper/thesis', 'checkout'), (portable, 'archive')):
        out = work / target
        out.mkdir()
        for master in MASTERS:
            with (out / (master + '.txt')).open('x') as log:
                run(source, 'latexmk', '-pdf', '-interaction=nonstopmode', '-halt-on-error',
                    f'-outdir={out}', master + '.tex', stdout=log, stderr=subprocess.STDOUT)
    run(tree, py, '-B', 'paper/thesis/check_build.py', work / 'checkout', work / 'archive', bundle)
    return bundle


def published(work, bundle):
    import pypdfium2 as pdfium
    from pypdf import PdfReader

    def contents(path):
        pdf = PdfReader(path)
        return [(page.extract_text(), [dict(link.get_object()['/A']) for link in page.get('/Annots', [])])
                for page in pdf.pages]

    def pages(path):
        with pdfium.PdfDocument(str(path)) as doc:
            for page in doc:
                bitmap = page.render(scale=2.5)
                yield sha256(bitmap.to_numpy().tobytes()).hexdigest()
                bitmap.close()
                page.close()

    with ZipFile(HERE / bundle.name) as old, ZipFile(bundle) as new:
        assert old.namelist() == new.namelist()
        assert all(old.read(n) == new.read(n) for n in old.namelist())
    for master in MASTERS:
        name = master + '.pdf'
        assert contents(HERE / name) == contents(work / 'checkout' / name), name
        assert list(pages(HERE / name)) == list(pages(work / 'checkout' / name)), name
    print('The shipped sources, text, link actions and 180 dpi renders agree with the reconstruction.')


def edition(tree):
    # Refresh the manifest only inside the reconstructed copy, after checking
    # the original 84 entries and comparing every delivered page and source.
    root = tree / 'paper/thesis'
    for name in ('uav_landing.pdf', 'technical_supplement.pdf', 'uav_landing_sources.zip'):
        shutil.copyfile(HERE / name, root / name)
    manifest = root / 'SHA256SUMS'
    files = {row.split('  ', 1)[1] for row in manifest.read_text().splitlines()}
    files.update(str(p.relative_to(tree)) for p in root.iterdir() if p != manifest)
    files.update(str(p.relative_to(tree)) for p in (tree / 'pics/landing_envelope').glob('*.pdf'))
    claims = 'docs/research/landing_envelope/claims.csv'
    files.add(claims)
    with (tree / claims).open(newline='') as stream:
        files.update(row['source_file'] for row in csv.DictReader(stream))
    manifest.write_text(''.join(f'{sha256((tree / name).read_bytes()).hexdigest()}  {name}\n'
                                for name in sorted(files)))
    check(tree, 'paper/thesis/SHA256SUMS')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new, empty workspace path outside this project')
    opt = parser.parse_args()
    target = opt.output.resolve()
    if target == ROOT or ROOT in target.parents:
        parser.error('Use a new directory outside the project.')
    target.mkdir()
    check(ROOT, 'paper/landing_envelope/SHA256SUMS')
    tree = prepare(target)
    published(target, build(tree, target))
    edition(tree)
