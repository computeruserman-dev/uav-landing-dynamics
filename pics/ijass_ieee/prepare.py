"""Assemble the IEEE artwork and typeset the three monochrome drawings."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / "landing_design"
FIGURE_2 = Path(__file__).resolve().parent / "fig2"
SUPPLEMENT = ("rail_suspension", "force_balances")
ORIGINAL = "fdd25aa3919524d3dc91d018fb5e31f7be837d188586b9070113a1c39f3c067f"


def prepare(out):
    out.mkdir(parents=True)
    if sha256((SOURCE / "approaches.pdf").read_bytes()).hexdigest() != ORIGINAL:
        raise ValueError("The archived approach plate changed")
    for name in ("approaches.pdf", "approaches.tex", "train_approach.png", "ship_approach.png",
                 "linework.tex", *(plate + ".tex" for plate in SUPPLEMENT)):
        shutil.copyfile(SOURCE / name, out / name)
    # The ready-to-use assembly keeps the offline LaTeX build independent of Blender.
    for name in ("landing_platform.tex", "landing_assembly.pdf", "assembly.blend",
                 "extract_view.py", "draw_assembly.py"):
        shutil.copyfile(FIGURE_2 / name, out / name)
    with tempfile.TemporaryDirectory() as tmp:
        for plate in ("landing_platform", *SUPPLEMENT):
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                            "-output-directory=" + tmp, plate + ".tex"], cwd=out,
                           check=True, stdout=subprocess.DEVNULL)
            log = (Path(tmp) / (plate + ".log")).read_text(errors="replace")
            if any(key in log for key in ("Warning:", "Overfull", "Missing character:")):
                raise ValueError("Check the drawing " + plate)
            shutil.copyfile(Path(tmp) / (plate + ".pdf"), out / (plate + ".pdf"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    prepare(parser.parse_args().out.resolve())
