"""Rebuild the restart plate with explicit hardware codes, leaving H038 data intact."""
from pathlib import Path
import re
import runpy
import sys
from tempfile import TemporaryDirectory

import matplotlib as mpl

mpl.use("Agg")
from matplotlib.text import Text

root = Path(__file__).resolve().parents[2]
script = root / "pics/touchdown_restart/plot.py"
output = Path(sys.argv[1])
output.parent.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory() as tmp:
    sys.argv = [str(script), str(Path(tmp) / "source")]
    obj = runpy.run_path(str(script))

fig, d = obj["fig"], obj["d"]
code = re.compile(r"\bC(10|25|50)\b")
for label in fig.findobj(Text):
    name = label.get_text()
    name = name.replace("Post-contact damping", "Damping change")
    name = name.replace("C25 versus C10", "C25D25 vs C25D10")
    label.set_text(code.sub(r"C25D\1", name))
d.set_xticks(range(4), ["B", "C25D10", "C25D25", "C25D50"])
fig.canvas.draw()
assert not any(code.search(label.get_text()) for label in fig.findobj(Text))
fig.savefig(output, metadata={"CreationDate": None, "ModDate": None})
