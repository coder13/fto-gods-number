"""Compare forward and inverse full-edge bounds on fresh CPU suffix roots."""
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
from model import allow, corner_tree, frames, moves, play, require, rotations, identity, step, solved
from global_checker_palette_masks import REGION
from extend23 import check


def digest(b):
    return sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tables", type=Path)
    p.add_argument("mask", type=Path)
    p.add_argument("mask_report", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("edge_table", type=Path)
    p.add_argument("cross", type=Path)
    p.add_argument("--seed", type=int, default=14920270103)
    p.add_argument("--bodies", type=int, default=8)
    p.add_argument("--corners", type=int, default=4)
    p.add_argument("--region", type=Path, default=REGION)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output required")
    t0 = time.perf_counter()
    cm = json.loads((a.cross / "manifest.json").read_text())
    require(digest((a.cross / "routes").read_bytes()) ==
            "b56908c337f462c211ce09d63aab7ed7a4b4c04575c5a73a6530cb5a5ca547cd" and
            digest((a.cross / "sites").read_bytes()) ==
            "d998c355375502ee7137b8677fbcea6ec458554463db9a4070ef208c4e7aab36" and
            all(digest((a.cross / str(i) / "distance").read_bytes()) == t["sha256"]
                for i,t in enumerate(cm["tables"])), "cross tables")
    def inverse(p):
        return bytes(p.index(i) for i in range(60))
    hs = set(rotations)
    require(identity in hs and all(inverse(h) in hs for h in hs), "frame inverses")
    require(all(step(h, k) in hs for h in hs for k in hs), "frame group")
    require(all(step(inverse(h), step(m, h)) in moves for h in hs for m in moves),
            "frame conjugation preserves unit moves")
    require(solved[24:36] == bytes(range(24,36)), "edge labels")
    require(digest(a.edge_table.read_bytes()) ==
            "36472de196e7147d66532775f8f481d0cf3e1b29e6d4aac27984c3ff9237e23c", "edge table")
    expected = {
        "edge_center_pattern.bin": "d57c00cc30d0064e213b29bd22c86bfb85c0b3e4d7adbb10587fb2ebcf4483be",
        "corner_edge_colour_pattern.bin": "b60e2a681a0f4fdb0a52b74875603fc7493841caa9a8b176c6930ba0575aa1fd",
        "joint-dist": "286ddbc0079195eefc408a53684b452e27c56cbef0eb903e564944a137b9689b",
        "weighted-R": "4be1ffdcbac5174c7decef245558c8b1b4443130ceabdb271f139918139f2676",
    }
    hashes = {n: digest((a.tables / n).read_bytes()) for n in expected}
    require(hashes == expected, "table hashes")
    meta = json.loads(a.mask_report.read_text())
    mask = a.mask.read_bytes()
    require(digest(mask) == meta["mask_sha256"] ==
            "cdc2c59098c0865aa456917529b788b14819fbb46b8b9b0afb8716b3ef6e8268", "mask")
    rm = json.loads((a.region / "manifest.json").read_text())
    raw = (a.region / "bodies.tsv").read_bytes()
    require(digest(raw) == rm["sha256"]["bodies.tsv"], "body manifest")
    bodies = [bytes.fromhex(l.split()[1]) for l in raw.decode().splitlines()]
    require(len(bodies) == 8192 and all(len(b) == 36 for b in bodies), "bodies")
    corners = sorted(corner_tree())
    require((a.tables / "corners").read_bytes() == b"".join(corners), "corner order")
    require(1 <= a.bodies <= 64 and 1 <= a.corners <= 32, "bounded panel")
    rng = Random(a.seed)
    chosen = rng.sample(range(len(bodies)), a.bodies)
    jobs, roots = [], []
    for b in chosen:
        prefix = []
        for _ in range(11):
            prefix.append(rng.choice([m for m in range(16)
                                      if not prefix or allow[16 * prefix[-1] + m]]))
        for c in rng.sample(range(11520), a.corners):
            original = corners[c] + bodies[b]
            root = play(original, prefix)
            jobs.append((b, c, prefix))
            roots.append(root + bytes([prefix[-1], 12]))
    controls = [play(frames[0], [rng.randrange(16) for _ in range(1 + i % 4)])
                for i in range(16)]
    with tempfile.TemporaryDirectory(prefix="fto-ratio-production-") as tmp:
        d = Path(tmp)
        names = ["moves", "syms", "corners", "sites", "colours", "allow",
                 "edge_center_pattern.bin", "corner_edge_colour_pattern.bin", "goals",
                 "joint-cs", "joint-side", "joint-dist", "joint-sp", "joint-sc",
                 "joint-action", "joint-sites", "joint-colours", "weighted-R", "sm"]
        for n in names:
            (d / n).symlink_to((a.tables / n).resolve())
        (d / "starts").write_bytes(b"")
        (d / "joint-controls").write_bytes(b"")
        (d / "descent").write_bytes(mask)
        (d / "gm").write_bytes(bytes(x for row in meta["symmetry_move_images"] for x in row))
        (d / "pilot-starts").write_bytes(b"".join(roots))
        exe = d / "pilot"
        subprocess.run(["c++", "-O3", "-std=c++17",
                        str(HERE / "cross_edge_full_search.cpp"), "-o", str(exe)], check=True)
        setup = time.perf_counter()
        runs = json.loads(subprocess.check_output([str(exe), str(d), "1000000", str(a.cross.resolve()), str(a.edge_table.resolve())], text=True))
        searched = time.perf_counter()
        # Positive controls are separate from the measured sample and yield.
        (d / "pilot-starts").write_bytes(b"".join(s + bytes([16, 8]) for s in controls))
        control_runs = json.loads(subprocess.check_output([str(exe), str(d), "1000000", str(a.cross.resolve()), str(a.edge_table.resolve())], text=True))
    verified = set()
    for run in runs:
        for i, tail in run["hits"]:
            check(roots[i][:60], [int(c, 16) for c in tail], limit=8)
            verified.add(digest(roots[i][:60]))
    for run in control_runs:
        require(run["found"] == len(controls), "positive control missed")
        for i, tail in run["hits"]:
            check(controls[i], [int(c, 16) for c in tail], limit=8)
    end = time.perf_counter()
    med = {str(m): median(r["seconds"] for r in runs if r["mode"] == m) for m in (0, 1)}
    report = dict(scope="Cross-gated actual bodies with sampled corners, legal random 11-turn prefixes; "
                  "twelve-turn suffix searches. Fixed-prefix scope only. No global credit.",
                  seed=a.seed, bodies=a.bodies, corners_per_body=a.corners, jobs=len(jobs), input_sha256=digest(b"".join(roots)),
                  tables=hashes, mask_sha256=digest(mask), cap_per_target=1000000,
                  edge_table_sha256=digest(a.edge_table.read_bytes()), setup_seconds=setup-t0, search_all_runs_seconds=searched-setup,
                  verification_and_controls_seconds=end-searched, median_seconds=med,
                  ratio=med["0"]/med["1"], verified_distinct_roots=len(verified),
                  runs=runs, positive_controls=16)
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k != "runs"}, indent=2))
    for r in runs:
        print({k:v for k,v in r.items() if k != "hits"})


if __name__ == "__main__":
    main()
