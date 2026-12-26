"""Build the article's Fig. 1 from an isolated copy of the shared vector drawing."""
from argparse import ArgumentParser
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

SOURCE = Path(__file__).resolve().parents[1] / "x500_landing"


def build(destination):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name in ("figure_fonts.tex", "landing_style.tex"):
            shutil.copyfile(SOURCE / name, work / name)
        page = (SOURCE / "physical_model.tikz").read_text()
        title = "Footprint viewed from above"
        if page.count(title) != 1:
            raise ValueError("Check the footprint label in the shared drawing")
        page = page.replace(title, "Assumed unloaded footprint")
        (work / "physical_model.tikz").write_text(page)
        driver = (SOURCE / "landing_schematics.tex").read_text()
        first = driver.split(r"\input{free_bodies.tikz}", 1)[0]
        if first == driver or r"\input{physical_model.tikz}" not in first:
            raise ValueError("Check the shared page order")
        (work / "geometry.tex").write_text(first + "\\end{document}\n")
        env = dict(os.environ, SOURCE_DATE_EPOCH="1798243200", FORCE_SOURCE_DATE="1", TZ="UTC")
        command = ["xelatex", "-no-shell-escape", "-interaction=nonstopmode",
                   "-halt-on-error", "geometry.tex"]
        result = subprocess.run(command, cwd=work, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        if result.returncode or "Missing character:" in result.stdout:
            raise RuntimeError(result.stdout[-3000:])
        with destination.open("xb") as f:
            f.write((work / "geometry.pdf").read_bytes())


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="New Fig. 1 PDF, outside the source directory")
    build(parser.parse_args().pdf)
