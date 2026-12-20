"""Use installed Times New Roman TrueType faces in the ReportLab plots."""
import os
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT = 'Times New Roman'


def register():
    """Register a matched regular and bold pair, allowing a custom font folder."""
    folders = (
        Path('/System/Library/Fonts/Supplemental'),
        Path('/Library/Fonts'),
        Path.home() / 'Library/Fonts',
        Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts',
        Path('/usr/share/fonts/truetype/msttcorefonts'),
        Path.home() / '.local/share/fonts',
        Path.home() / '.fonts',
    )
    if os.environ.get('TNR_FONT_DIR'):
        folders = (Path(os.environ['TNR_FONT_DIR']).expanduser(),)
    names = (('Times New Roman.ttf', 'Times New Roman Bold.ttf'),
             ('times.ttf', 'timesbd.ttf'),
             ('Times_New_Roman.ttf', 'Times_New_Roman_Bold.ttf'))
    for folder in folders:
        for regular, bold in names:
            if (folder / regular).is_file() and (folder / bold).is_file():
                faces = (TTFont('Body', str(folder / regular)), TTFont('Bold', str(folder / bold)))
                if any(face.face.familyName != FONT.encode() for face in faces):
                    raise ValueError(f'Expected {FONT} in {folder}')
                for face in faces:
                    pdfmetrics.registerFont(face)
                return
    raise FileNotFoundError(f'Install {FONT} or set TNR_FONT_DIR to its TrueType folder.')
