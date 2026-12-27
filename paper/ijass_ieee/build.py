"""Reconstruct the IEEE edition from the frozen journal bundle and verify two clean builds."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from check_pdfs import verify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REV = "140bd1f94ec1d17ac55f07157bfa909166898c86"
BUNDLE = "uav_landing_sources.zip"
JOURNAL = "68cc783168c337165f1add050ef91cf16640ca0c8104a229e72bdc022ee5061a"
CLASS = "b0eb3567b81aec7fe98144a3ad283eeac2d31035bb19e0d9dcba7da190f18d9d"
MASTERS = ("uav_landing", "technical_supplement")
ENV = dict(os.environ, SOURCE_DATE_EPOCH="1798243200", FORCE_SOURCE_DATE="1", TZ="UTC")


def digest(data):
    return sha256(data).hexdigest()


def contents(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def manifest(files):
    return "".join(f"{digest(files[name])}  {name}\n" for name in sorted(files)).encode()


def run(folder, *args):
    subprocess.run(args, cwd=folder, env=ENV, check=True)


def inputs(review, template):
    if review:
        raw = review.read_bytes()
    else:
        raw = subprocess.check_output(["git", "show", f"{REV}:paper/ijass/{BUNDLE}"], cwd=ROOT)
    if digest(raw) != JOURNAL:
        raise ValueError("Expected the H095 journal source ZIP")
    # For a rebuild the local distribution already contains the original class.
    with ZipFile(template or HERE / BUNDLE) as archive:
        cls = archive.read("IEEEtran.cls" if template else "paper/ijass/IEEEtran.cls")
    if digest(cls) != CLASS:
        raise ValueError("Unexpected IEEEtran class")
    return raw, cls


def prepare(folder, raw, cls):
    with ZipFile(BytesIO(raw)) as original:
        for name in original.namelist():
            if name.startswith("pics/x500_landing/") or name in (
                    "SHA256SUMS", "pics/ijass/geometry.py", "pics/ijass/geometry.pdf"):
                continue
            original.extract(name, folder)
    guide = folder / "README.md"
    historical = guide.read_text().split("## Reproduce the simulation\n", 1)[1]
    guide.write_text((HERE / "PORTABLE.md").read_text() + "\n## Reproduce the simulation\n" + historical)
    papers = folder / "paper/ijass"
    before = "\n".join(p.read_text() for p in sorted(papers.glob("*.tex")))
    run(papers, "patch", "-p1", "-F", "0", "-t", "-i", HERE / "columns.patch")
    for file in ("layout.tex", "uav_landing.tex", "technical_supplement.tex", "check_pdfs.py"):
        shutil.copyfile(HERE / file, papers / file)
    (papers / "IEEEtran.cls").write_bytes(cls)
    after = "\n".join(p.read_text() for p in sorted(papers.glob("*.tex")))
    for pattern in (r"\\res\{\w+\}", r"\\Rows[A-Za-z]+", r"\\cite(?:\[[^]]+\])?\{[^}]+\}",
                    r"\\bibitem\{\w+\}", r"\\doi\{[^}]+\}", r"https://[^}\s]+"):
        assert Counter(re.findall(pattern, before)) == Counter(re.findall(pattern, after)), pattern
    assert re.findall(r"\\bibitem\{(\w+)\}", before) == re.findall(r"\\bibitem\{(\w+)\}", after)
    assert len(set(re.findall(r"\\bibitem\{(\w+)\}", after))) == 15
    assert not re.search(r"\\bibitem\{\w+\}\s+and\b", after)
    assert not list(folder.rglob("*.orig")) and not list(folder.rglob("*.rej"))
    run(ROOT, sys.executable, "-B", ROOT / "pics/ijass_ieee/prepare.py", folder / "pics/landing_design")
    (folder / "SHA256SUMS").write_bytes(manifest(contents(folder)))


def archive(folder, target, external):
    files = contents(folder)
    with ZipFile(target, "x") as bundle:
        for name, value in files.items():
            info = ZipInfo(name, (2026, 12, 26, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, value, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(target) as bundle:
        assert not bundle.testzip()
        bundle.extractall(external)
    assert contents(external) == files
    print("Portable source files including the manifest", len(files))


def compile_both(folder, out):
    out.mkdir()
    papers = folder / "paper/ijass"
    for doc in MASTERS:
        with (out / (doc + ".build.log")).open("wb") as stream:
            subprocess.run(["latexmk", "-norc", "-pdf", "-halt-on-error", "-interaction=nonstopmode",
                            "-outdir=" + str(out), doc + ".tex"], cwd=papers, env=ENV,
                           check=True, stdout=stream, stderr=subprocess.STDOUT)
        log = (out / (doc + ".log")).read_text(errors="replace")
        assert "(./IEEEtran.cls" in log, doc
        assert not re.search(r"Warning:|Overfull|Underfull|undefined|multiply defined|Missing character:", log), doc
        aux = (out / (doc + ".aux")).read_text()
        if doc == MASTERS[0]:
            for key, number in (("approaches", 1), ("layout", 2), ("histories", 3), ("guide", 6)):
                assert r"\newlabel{fig:" + key + "}{{" + str(number) + "}" in aux
            assert re.search(r"\\newlabel\{sec:range\}.*?IV-E", aux)
        else:
            assert r"\newlabel{fig:rail}{{S1}" in aux and r"\newlabel{fig:freebody}{{S2}" in aux
            assert r"\newlabel{tab:strata}{{S11}" in aux
            assert r"\numberline {S2.4}Work and the timing" in aux
    return out


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="Fresh directory outside the checkout")
    parser.add_argument("--template", type=Path, help="Original IEEE Transactions template ZIP")
    parser.add_argument("--review-zip", type=Path, help="Original H095 ZIP if the Git object is unavailable")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True)
    source, external, delivery = work / "source", work / "portable", work / "delivery"
    delivery.mkdir()
    prepare(source, *inputs(args.review_zip, args.template))
    archive(source, delivery / BUNDLE, external)
    run(external, sys.executable, "-B", "paper/ijass/tabulate_results.py", work / "regenerated")
    assert contents(work / "regenerated") == contents(source / "paper/ijass/generated")
    left = compile_both(source, work / "local")
    right = compile_both(external, work / "extracted")
    for doc in MASTERS:
        name = doc + ".pdf"
        assert (left / name).read_bytes() == (right / name).read_bytes(), name
        verify(left / name, doc != MASTERS[0])
        shutil.copyfile(left / name, delivery / name)
    (delivery / "SHA256SUMS").write_bytes(manifest(contents(delivery)))
    print("Both builds match. Delivery directory", delivery)


if __name__ == "__main__":
    main()
