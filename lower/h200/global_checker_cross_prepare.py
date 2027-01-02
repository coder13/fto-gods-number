"""Prepare the native search inputs used by the cross-palette comparison."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corner_edge_colour_pattern as cc
import edge_center_pattern as ec
from model import allow, corner_tree, frames, group_actions, moves, require, step


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("bundle", "ratio", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output")
    manifest = json.loads((a.bundle / "manifest.json").read_text())
    files = {n: (a.bundle / n).read_bytes() for n in manifest["sha256"]}
    require(all(sha256(b).hexdigest() == manifest["sha256"][n]
                for n, b in files.items()), "bundle")
    ratio = a.ratio.read_bytes()
    require(sha256(ratio).hexdigest() ==
            "4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676", "ratio")
    corners = sorted(corner_tree())
    require(files["corners.bin"] == b"".join(corners), "corner order")
    a.output.mkdir()
    d = a.output
    for n, src in [("joint-cs","corner-sym-u16le.bin"),("joint-side","side-corner-u16le.bin"),
                   ("joint-dist","distance-u8.bin"),("joint-sp","palette-site-u8.bin"),
                   ("joint-sc","palette-colour-u8.bin"),("joint-action","side-action-u8.bin")]:
        (d/n).write_bytes(files[src])
    for n, data in {
        "moves": b"".join(moves), "syms": b"".join(p+c for p,c in group_actions()[::36]),
        "corners": b"".join(corners), "sites": bytes(ec.SITES)+bytes(cc.AS),
        "colours": bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)),
        "allow": allow, "goals": b"".join(frames), "joint-sites": bytes(manifest["sites"]),
        "joint-colours": bytes(manifest["colours"].index(i) if i in manifest["colours"] else 255
                               for i in range(60)),
        "weighted-R": ratio, "starts": b"", "joint-controls": b""
    }.items():
        (d/n).write_bytes(data)
    side = files["side-action-u8.bin"][:60]
    inv = bytes(side.index(i) for i in range(60))
    (d/"sm").write_bytes(bytes(moves.index(step(inv, step(m, side))) for m in moves))
    with tempfile.TemporaryDirectory(prefix="fto-pattern-build-") as tmp:
        for mod, name in [(ec,"edge_center_pattern.bin"),(cc,"corner_edge_colour_pattern.bin")]:
            exe, table = Path(tmp)/"build", Path(tmp)/"table"
            subprocess.run(["c++","-O3","-std=c++17",str(Path(mod.__file__).with_suffix(".cpp")),
                            "-o",str(exe)], check=True)
            mod.build(exe, table)
            table.rename(d/name)


if __name__ == "__main__":
    main()
