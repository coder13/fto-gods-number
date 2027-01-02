"""Compare cross-palette and existing masked/ratio DFS on frozen targets."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import tempfile

from extend23 import check
from model import frames, moves, play, require, step

HERE = Path(__file__).resolve().parent
HOLDOUT = HERE / "repeated_edge/joint-palette-ratio-holdout.hex"


def digest(b):
    return sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "cross", "descent", "descent_report", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output")
    raw = bytes.fromhex("".join(HOLDOUT.read_text().split()))
    require(len(raw)==128*61 and digest(raw) ==
            "4201c12785a21b3ba8e2e72df52d8a2362ea389994bc57a80f218a5844b31440", "holdout")
    report = json.loads(a.descent_report.read_text())
    require(digest(a.descent.read_bytes()) == report["mask_sha256"] ==
            "cdc2c59098c0865aa456917529b788b14819fbb46b8b9b0afb8716b3ef6e8268", "mask")
    require(digest((a.baseline/"weighted-R").read_bytes()) ==
            "4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676", "ratio")
    with tempfile.TemporaryDirectory(prefix="fto-cross-search-") as tmp:
        d=Path(tmp)
        for f in a.baseline.iterdir():
            if f.is_file() and f.name!="starts":
                (d/f.name).symlink_to(f.resolve())
        (d/"starts").write_bytes(raw)
        (d/"cross-starts").write_bytes(raw)
        rng = Random(231704)
        controls = [play(frames[i % len(frames)], [rng.randrange(16) for _ in range(1+i%6)])
                    for i in range(24)]
        (d/"cross-controls").write_bytes(b"".join(controls))
        (d/"descent").symlink_to(a.descent.resolve())
        (d/"gm").write_bytes(bytes(x for row in report["symmetry_move_images"] for x in row))
        side=(d/"joint-action").read_bytes()[:60]
        inv=bytes(side.index(i) for i in range(60))
        (d/"sm").write_bytes(bytes(moves.index(step(inv,step(m,side))) for m in moves))
        exe=d/"search"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_cross_search.cpp"),
                        "-o",str(exe)],check=True)
        result=json.loads(subprocess.check_output([str(exe),str(d),str(a.cross.resolve())]))
    for i,(status,tail) in enumerate(result["cases"]):
        if status==1:
            check(raw[61*i:61*i+60],[int(c,16) for c in tail],limit=12)
    require(len(result["controls"]) == len(controls), "control count")
    for s, tail in zip(controls, result["controls"]):
        check(s, [int(c,16) for c in tail], limit=12)
    result.update(scope="128 frozen fixed-prefix CPU searches at budget 12; "
                  "cross gate after ordinary descent mask and static ratio. "
                  "No global coverage or GPU claim.",
                  median_seconds={str(m):median(r["seconds"] for r in result["runs"]
                                              if r["mode"]==m) for m in (0,1)},
                  holdout_sha256=digest(raw))
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="cases"},indent=2))


if __name__=="__main__":
    main()
