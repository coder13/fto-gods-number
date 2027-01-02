"""Build the local, hash-checked tables used by the ratio/mask pilot."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import corner_edge_colour_pattern as cc
import edge_center_pattern as ec
from model import allow, corner_tree, frames, group_actions, moves, require, step


def digest(b):
    return sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("bundle", "ratio", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output required")
    manifest = json.loads((a.bundle / "manifest.json").read_text())
    require(manifest["format"] == "corner-palette-v1", "bundle format")
    files = {n: (a.bundle / n).read_bytes() for n in manifest["sha256"]}
    require(all(digest(b) == manifest["sha256"][n] for n, b in files.items()), "bundle hashes")
    ratio = a.ratio.read_bytes()
    require(digest(ratio) == "4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676", "ratio")
    corners = sorted(corner_tree())
    require(files["corners.bin"] == b"".join(corners), "corner order")
    a.output.mkdir(parents=True)
    def put(n, b):
        (a.output / n).write_bytes(b)
    put("moves", b"".join(moves))
    put("syms", b"".join(p + c for p, c in group_actions()[::36]))
    put("corners", b"".join(corners))
    put("sites", bytes(ec.SITES) + bytes(cc.AS))
    put("colours", bytes(ec.COLORS.index(i) if i in ec.COLORS else 255 for i in range(60)))
    put("allow", allow)
    put("goals", b"".join(frames))
    for n, src in (("joint-cs", "corner-sym-u16le.bin"), ("joint-side", "side-corner-u16le.bin"),
                   ("joint-dist", "distance-u8.bin"), ("joint-sp", "palette-site-u8.bin"),
                   ("joint-sc", "palette-colour-u8.bin"), ("joint-action", "side-action-u8.bin")):
        put(n, files[src])
    put("joint-sites", bytes(manifest["sites"]))
    put("joint-colours", bytes(manifest["colours"].index(i) if i in manifest["colours"] else 255
                               for i in range(60)))
    put("weighted-R", ratio)
    side = files["side-action-u8.bin"][:60]
    inv = bytes(side.index(i) for i in range(60))
    put("sm", bytes(moves.index(step(inv, step(v, side))) for v in moves))
    for mod, name in ((ec, "edge_center_pattern.bin"), (cc, "corner_edge_colour_pattern.bin")):
        exe = a.output / (mod.__name__ + "-build")
        subprocess.run(["c++", "-O3", "-std=c++17", str(Path(mod.__file__).with_suffix(".cpp")),
                        "-o", str(exe)], check=True)
        mod.build(exe, a.output / name)
        exe.unlink()
    require(digest((a.output / "edge_center_pattern.bin").read_bytes()) ==
            "d57c00cc30d0064e213b29bd22c86bfb85c0b3e4d7adbb10587fb2ebcf4483be", "edge table")
    require(digest((a.output / "corner_edge_colour_pattern.bin").read_bytes()) ==
            "b60e2a681a0f4fdb0a52b74875603fc7493841caa9a8b176c6930ba0575aa1fd", "corner table")


if __name__ == "__main__":
    main()
