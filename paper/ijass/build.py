"""Create and rebuild the two PDFs and a deterministic, self-contained editing bundle."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data/ijass"
DOCS = ("uav_landing", "technical_supplement")
CONFIG = json.loads((ROOT / "config/ijass/phase.json").read_text())
SOURCE_DATE = 1798243200  # Reproducible document build epoch, 26 December 2026.


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest(files):
    return "".join(f"{sha(files[k])}  {k}\n" for k in sorted(files)).encode()


def verify_data():
    paths = {p.relative_to(DATA).as_posix(): p.read_bytes()
             for p in DATA.rglob("*") if p.is_file() and p.suffix in (".gz", ".csv", ".json")}
    if manifest(paths) != (DATA / "SHA256SUMS").read_bytes():
        raise ValueError("Data differ from the reference checksums")
    print("Verified", len(paths), "input and result files")


def dependencies():
    instructions = (HERE / "PORTABLE.md").read_text().replace("](../../", "](")
    files = {"README.md": instructions.encode()}
    # Include compact reductions, time traces and plot inputs. Full grids have a separate manifest.
    for pattern in ("paper/ijass/*.tex", "paper/ijass/generated/values.*",
                    "paper/ijass/tabulate_results.py", "config/ijass/*.json",
                    "simulation/ijass/*.py", "simulation/ijass/tests/*.py",
                    "docs/research/ijass/audit.py", "docs/research/ijass/check_refinement.py",
                    "pics/ijass/*.pdf", "pics/ijass/figures.py", "pics/ijass/geometry.py",
                    "pics/landing_figures/style.py",
                    "pics/x500_landing/*.tikz", "pics/x500_landing/*.tex",
                    "pics/x500_landing/landing_schematics.pdf", "data/ijass/examples/*",
                    "data/ijass/baseline/*.csv", "data/ijass/baseline/audit.json",
                    "data/ijass/checks/*.csv", "data/ijass/decisions/*.csv", "data/ijass/precision/*.csv",
                    "data/ijass/transient.csv", "data/ijass/guide.csv", "data/ijass/observation/*.csv",
                    "data/ijass/refinement/*.csv", "data/ijass/SHA256SUMS"):
        for p in sorted(ROOT.glob(pattern)):
            if p.is_file() and not p.name.startswith("."):
                files[p.relative_to(ROOT).as_posix()] = p.read_bytes()
    for path, expected in sorted(CONFIG["inputs_sha256"].items()):
        buf = subprocess.check_output(["git", "show", CONFIG["solver_revision"]+":"+path], cwd=ROOT)
        if sha(buf) != expected:
            raise ValueError("Pinned source changed at "+path)
        files["solver/"+path] = buf
    files["SHA256SUMS"] = manifest(files)
    return files


def package(target, files):
    with ZipFile(target, "x") as z:
        for name, buf in sorted(files.items()):
            info = ZipInfo(name, (2026, 12, 26, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, buf, compress_type=ZIP_DEFLATED, compresslevel=9)


def compile_both(folder, build):
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(SOURCE_DATE), FORCE_SOURCE_DATE="1", TZ="UTC")
    build.mkdir(parents=True)
    for doc in DOCS:
        logfile = build / (doc+".build.log")
        cmd = ["latexmk", "-norc", "-pdf", "-interaction=nonstopmode", "-halt-on-error",
               "-outdir="+str(build), doc+".tex"]
        with logfile.open("wb") as log:
            job = subprocess.run(cmd, cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT)
        if job.returncode:
            print(logfile.read_text(errors="replace")[-1500:])
            job.check_returncode()
        log = (build / (doc+".log")).read_text(errors="replace")
        failures = [s for s in log.splitlines() if re.search(r"Warning:|Overfull|Underfull|undefined|multiply defined", s)]
        if failures:
            raise RuntimeError((doc, failures))
        print(doc, sha((build / (doc+".pdf")).read_bytes()))


def check_archive(path, folder, files):
    with ZipFile(path) as archive:
        assert sorted(archive.namelist()) == sorted(files)
        assert archive.testzip() is None
        for key in sorted(files):
            assert archive.read(key) == files[key]
            assert not Path(key).is_absolute() and ".." not in Path(key).parts
        archive.extractall(folder)
    print("Verified", len(files), "portable files")
    print("Checking table regeneration outside Git")
    import sys
    subprocess.run([sys.executable, "-B", "paper/ijass/tabulate_results.py", "regenerated"],
                   check=True, cwd=folder)
    for name in ("values.tex", "values.csv"):
        assert (folder / "regenerated" / name).read_bytes() == (HERE / "generated" / name).read_bytes()


def validate_sources():
    files = list(HERE.glob("*.tex"))
    text = "\n".join(f.read_text() for f in files)
    citations = {item for group in re.findall(r"\\cite(?:\[[^]]+\])?\{([^}]+)\}", text)
                 for item in group.split(",")}
    references = re.findall(r"\\bibitem\{([^}]+)\}", text)
    assert len(references) == len(set(references)) and set(references) == citations
    values = (HERE / "generated/values.tex").read_text()
    used = set(re.findall(r"\\res\{([^}]+)\}", text))
    defined = set(re.findall(r"\\csname IJ([A-Za-z0-9]+)\\endcsname", values))
    assert used <= defined
    tables = set(re.findall(r"\\Rows([A-Za-z]+)", text))
    assert tables == set(re.findall(r"\\newcommand\{\\Rows([A-Za-z]+)\}", values))
    assert all(k not in text for k in ("TODO", "TBD", "??", "/Users/", "/private/"))
    print("Verified", len(citations), "references,", len(used), "distinct result keys and", len(tables), "tables")


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="New delivery directory")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    validate_sources()
    verify_data()
    files = dependencies()
    archive = out / "uav_landing_sources.zip"
    package(archive, files)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        check_archive(archive, tmp / "portable", files)
        compile_both(HERE, tmp / "repository")
        compile_both(tmp / "portable/paper/ijass", tmp / "external")
        for doc in DOCS:
            name = doc+".pdf"
            assert (tmp / "repository" / name).read_bytes() == (tmp / "external" / name).read_bytes()
            shutil.copyfile(tmp / "repository" / name, out / name)
    (out / "SHA256SUMS").write_bytes(manifest({p.name: p.read_bytes() for p in out.iterdir()}))
    print("Both builds matched byte for byte")


if __name__ == "__main__":
    main()
