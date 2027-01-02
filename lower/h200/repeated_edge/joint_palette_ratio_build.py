"""Build Pi's weighted 2A+B table from a checked joint-palette bundle."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import corner_tree, frames, moves, require

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("bundle", "output"):
        p.add_argument(n, type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output required")
    m = json.loads((a.bundle/"manifest.json").read_text())
    require(all(sha256((a.bundle/n).read_bytes()).hexdigest() == h
                for n,h in m["sha256"].items()), "bundle hash")
    corners = sorted(corner_tree())
    require((a.bundle/"corners.bin").read_bytes() == b"".join(corners), "corner order")
    ci = {c:i for i,c in enumerate(corners)}
    sites, colours = m["sites"], m["colours"]
    with tempfile.TemporaryDirectory(prefix="fto-ratio-build-") as tmp:
        d = Path(tmp)
        (d/"corner-moves").write_bytes(b"".join(
            ci[bytes(c[mv[j]] for j in range(24))].to_bytes(2, "little")
            for c in corners for mv in moves))
        (d/"palette-moves").write_bytes(bytes(
            sites.index(mv[j]) for mv in moves for j in sites))
        (d/"goals").write_bytes(b"".join(
            ci[f[:24]].to_bytes(2, "little") +
            bytes(colours.index(f[j]) for j in sites) for f in frames))
        exe = d/"build"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"joint_palette_ratio_build.cpp"),
                        "-o",str(exe)], check=True)
        subprocess.run([str(exe),str(a.bundle.resolve()),str(d)], check=True)
        data = (d/"weighted-2A-B.bin").read_bytes()
    require(sha256(data).hexdigest() ==
            "4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676", "ratio hash")
    a.output.write_bytes(data)

if __name__ == "__main__":
    main()
