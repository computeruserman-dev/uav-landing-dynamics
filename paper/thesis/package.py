"""Build a deterministic source-only ZIP beside an independent evidence archive."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sources():
    parts = {"uav_landing", "technical_supplement"}
    assets = set()
    files = {}
    while parts:
        part = parts.pop()
        name = part+".tex"
        if name in files:
            continue  # The two masters share the layout and figure definitions.
        src = (HERE / name).read_bytes()
        files[name] = src
        parts.update(re.findall(r"\\input\{([a-z0-9_]+)\}", src.decode()))
        for path in re.findall(r"\\LandingWide\{([a-z0-9_/]+)\}", src.decode()):
            assets.add("pics/"+path+".pdf")
        for path in re.findall(r"\{\\LandingRoot ([a-z0-9_/]+\.pdf)\}", src.decode()):
            assets.add("pics/"+path)
    assert len(files) == 17 and len(assets) == 11
    files.update({p: (ROOT / p).read_bytes() for p in assets})
    files["README.md"] = (HERE / "portable.md").read_bytes()
    files["SHA256SUMS"] = "".join(f"{sha256(files[n]).hexdigest()}  {n}\n"
                                  for n in sorted(files)).encode()
    return files


def package(output):
    files = sources()
    with ZipFile(output, "x") as archive:
        for name in sorted(files):
            meta = ZipInfo(name, (2026, 12, 21, 0, 0, 0))
            meta.external_attr = 0o100644 << 16
            archive.writestr(meta, files[name], compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(output) as archive:
        assert archive.namelist() == sorted(files)
        assert all(archive.read(n) == data for n, data in files.items())
    print("Verified", len(files), "entries in", output)


if __name__ == "__main__":
    package(Path(sys.argv[1]))
