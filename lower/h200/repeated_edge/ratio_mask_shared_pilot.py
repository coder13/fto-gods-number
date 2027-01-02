"""Compare direct and shared root projections over complete corner panels."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import allow, corner_tree, frames, play, require, undo
from global_checker_palette_masks import REGION
from extend23 import check


def digest(b):
    return sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("tables", "mask", "mask_report", "output"):
        p.add_argument(n, type=Path)
    p.add_argument("--region", type=Path, default=REGION)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output")
    start = time.perf_counter()
    meta = json.loads(a.mask_report.read_text())
    mask = a.mask.read_bytes()
    require(digest(mask) == meta["mask_sha256"] ==
            "cdc2c59098c0865aa456917529b788b14819fbb46b8b9b0afb8716b3ef6e8268", "mask")
    for n, h in (("weighted-R", "4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676"),
                 ("joint-dist", "286ddbc0079195eefc408a53684b452e27c56cbef0eb903e564944a137b9689b"),
                 ("edge_center_pattern.bin", "d57c00cc30d0064e213b29bd22c86bfb85c0b3e4d7adbb10587fb2ebcf4483be"),
                 ("corner_edge_colour_pattern.bin", "b60e2a681a0f4fdb0a52b74875603fc7493841caa9a8b176c6930ba0575aa1fd")):
        require(digest((a.tables / n).read_bytes()) == h, n)
    rm = json.loads((a.region / "manifest.json").read_text())
    raw = (a.region / "bodies.tsv").read_bytes()
    require(digest(raw) == rm["sha256"]["bodies.tsv"], "region")
    bodies = [bytes.fromhex(l.split()[1]) for l in raw.decode().splitlines()]
    require(len(bodies) == 8192 and all(len(b) == 36 for b in bodies), "bodies")
    corners = sorted(corner_tree())
    require((a.tables / "corners").read_bytes() == b"".join(corners), "corners")
    rng = Random(14920270102)
    def scramble(n):
        w = []
        for _ in range(n):
            w.append(rng.choice([m for m in range(16) if not w or allow[16*w[-1]+m]]))
        return w
    jobs = [(bodies[b], scramble(14), "actual") for b in rng.sample(range(8192), 2)]
    # Include one planted positive panel to exercise replay and root filtering.
    w = scramble(16)
    original = play(frames[0], undo(w))
    check(original, w)
    require(original[:24] in corners, "control corner")
    jobs.append((original[24:], w[:14], "control"))
    with tempfile.TemporaryDirectory(prefix="fto-ratio-shared-") as tmp:
        d = Path(tmp)
        names = ["moves", "syms", "corners", "sites", "colours", "allow", "goals",
                 "edge_center_pattern.bin", "corner_edge_colour_pattern.bin", "joint-cs",
                 "joint-side", "joint-dist", "joint-sp", "joint-sc", "joint-action",
                 "joint-sites", "joint-colours", "weighted-R", "sm"]
        for n in names:
            (d / n).symlink_to((a.tables / n).resolve())
        (d / "starts").write_bytes(b"")
        (d / "joint-controls").write_bytes(b"")
        (d / "descent").write_bytes(mask)
        (d / "gm").write_bytes(bytes(x for row in meta["symmetry_move_images"] for x in row))
        (d / "root-jobs").write_bytes(b"".join(b + bytes(w) + bytes([255])*(16-len(w))
                                               for b,w,_ in jobs))
        exe = d / "pilot"
        subprocess.run(["c++", "-O3", "-std=c++17", str(HERE / "ratio_mask_shared_pilot.cpp"),
                        "-o", str(exe)], check=True)
        ready = time.perf_counter()
        result = json.loads(subprocess.check_output([str(exe), str(d), "5000"], text=True))
        searched = time.perf_counter()
    counts = {"actual": 0, "control": 0}
    for j,c,tail in result["hits"]:
        b,w,kind = jobs[j]
        check(corners[c] + b, w + [int(x,16) for x in tail])
        counts[kind] += 1
    require(counts["control"] > 0, "planted control")
    end = time.perf_counter()
    runs = result["runs"]
    med = {str(m): median(r["seconds"] for r in runs if r["cached"] == m) for m in (False, True)}
    report = dict(scope="Two actual bodies and one planted control body, each with all 11520 "
                        "corners and a fixed 14-turn prefix. Bounded suffix DFS, no global credit.",
                  jobs=[dict(body=b.hex(), prefix=w, kind=k) for b,w,k in jobs],
                  mask_sha256=digest(mask), cap_per_target=5000, runs=runs,
                  verified_hits=counts, setup_seconds=ready-start, search_all_runs_seconds=searched-ready,
                  replay_seconds=end-searched, median_seconds=med,
                  ratio=med["False"]/med["True"])
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k != "jobs"}, indent=2))


if __name__ == "__main__":
    main()
