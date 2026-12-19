"""Build the seven X500 diagrams in a separate output directory."""

import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from pypdf import PdfReader
import pypdfium2 as pdfium


ROOT = Path(__file__).resolve().parent
SHEET = ("physical_model", "free_bodies", "rail_vehicle")
DETAILS = ("eq01_rotation", "eq05_06_gap", "eq08_09_contact", "eq16_guide_moments")
DPI = 600


def check_pdf(pdf, count):
    pages = PdfReader(pdf).pages
    if len(pages) != count:
        raise ValueError(f"Expected {count} pages in {pdf.name}")
    for page in pages:
        fonts = page["/Resources"]["/Font"]
        if not fonts or not page.extract_text().strip():
            raise ValueError(f"Missing text in {pdf.name}")
        for ref in fonts.values():
            font = ref.get_object()
            if "TimesNewRomanPS" not in font["/BaseFont"]:
                raise ValueError(f"Unexpected font {font['/BaseFont']} in {pdf.name}")
            descendant = font["/DescendantFonts"][0].get_object()
            if "/FontFile2" not in descendant["/FontDescriptor"]:
                raise ValueError(f"Missing embedded TrueType font in {pdf.name}")


def build(source, names, output):
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run(
            ["xelatex", "-halt-on-error", "-interaction=nonstopmode",
             f"-output-directory={temp}", source.name],
            cwd=source.parent, check=True,
        )
        log = (Path(temp) / source.with_suffix(".log").name).read_text(errors="replace")
        if "Missing character:" in log:
            raise ValueError(f"Missing glyph in {source.name}")
        pdf = Path(temp) / source.with_suffix(".pdf").name
        check_pdf(pdf, len(names))
        output.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf, output / pdf.name)
        with pdfium.PdfDocument(pdf) as document:
            for index, name in enumerate(names):
                image = document[index].render(scale=DPI / 72).to_pil()
                image.save(output / f"{name}.png", dpi=(DPI, DPI))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New or empty output directory")
    out = parser.parse_args().output.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("Choose a new or empty output directory.")
    build(ROOT / "landing_schematics.tex", SHEET, out)
    for name in DETAILS:
        build(ROOT / name / f"{name}.tex", (name,), out / name)
