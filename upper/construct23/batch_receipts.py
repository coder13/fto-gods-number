"""Verify a frozen candidate union against explicit full-state inventories.

The output is a receipt audit, not a diameter proof. This script never starts
a search. It uses the named local inventories and records their hashes.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
WORK = Path("data/experiments")
sys.path[:0] = [str(ROOT / "upper/construct23/residual23"), str(ROOT / "lower/h200")]
from model import corner_tree, frames, play, undo
from finalize import canonical
from extend23 import check
from neighbor_seeds import ACTIONS
from extend_gaps import transform

def sha(b):
    return hashlib.sha256(b).hexdigest()

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--baseline", action="append", type=Path, default=[])
    ap.add_argument("--fixed-bank", action="append", default=[], metavar="ROW=TSV")
    ap.add_argument("--sha256")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--lean", action="store_true", help="Emit receipts outside the named baseline and inventory")
    ap.add_argument("--check-lean", action="store_true", help="Check emitted files sequentially with Lean 4.37.1")
    args = ap.parse_args()
    require(not args.check_lean or args.lean, "--check-lean requires --lean")
    args.out.mkdir(parents=True, exist_ok=True)
    qpath = WORK / "month/live24.json"
    rows_path = ROOT / "lower/h200/results/global-return-gaps.tsv"
    pre = WORK / "gpu-preflight"
    finals = ROOT / "upper/construct23/residual23/final.tsv"
    tracked = [args.input, *args.baseline, qpath, rows_path, pre/"bodycanon.bin",
               pre/"known-canon.bin", finals]
    require(not args.sha256 or sha(args.input.read_bytes()) == args.sha256, "input hash")
    q = json.loads(qpath.read_text())["eligible"]
    bodies = [bytes.fromhex(l.split()[0]) for l in rows_path.read_text().splitlines()]
    corners = sorted(corner_tree())

    def verified(path):
        rows = json.loads(path.read_text())
        result = {}
        for r in rows:
            i, row, corner = r["index"], r["row"], r["corner"]
            x = corners[corner] + bodies[row]
            require(x.hex() == r["state"], "full state")
            require((q[i]["row"], q[i]["corner"]) == (row, corner), "index")
            key = sha(canonical(x))
            require(key == r["canonical_sha256"] == q[i]["canonical_sha256"], "canonical")
            w = [int(c, 16) for c in r["word"]]
            require(len(w) == r["length"] <= 23, "cost")
            require(check(x, w) == frames[r["goal"]] == play(x, w), "dual replay")
            require(play(frames[r["goal"]], undo(w)) == x, "inverse replay")
            require(key not in result, "duplicate full-state orbit")
            result[key] = r
        return result

    incoming = verified(args.input)
    baseline = set()
    for p in args.baseline:
        baseline.update(verified(p))
    raw_b = (pre/"bodycanon.bin").read_bytes()
    raw_k = (pre/"known-canon.bin").read_bytes()
    require(len(raw_b) % 60 == len(raw_k) % 60 == 0, "inventory layout")
    bodies_done = {raw_b[i+24:i+60] for i in range(0, len(raw_b), 60)}
    known = {raw_k[i:i+60] for i in range(0, len(raw_k), 60)}
    final = {l.split()[0] for l in finals.read_text().splitlines()[1:]
             if int(l.split()[1]) <= 23}
    explicit = defaultdict(list)
    base_dir = ROOT / "upper/construct23"
    hitfiles = sorted(base_dir.glob("*_hits.tsv")) + [base_dir / n for n in
                ("wave_direct.tsv", "wave_gaps.tsv", "extend_gaps.tsv")]
    tracked.extend(hitfiles)
    for p in hitfiles:
        for line in p.read_text().splitlines():
            if line.strip():
                r, c, w = line.split()[:3]
                explicit[corners[int(c)] + bodies[int(r)]].append((p.name, int(r), int(c), w))
    corner_ids = {c: i for i, c in enumerate(corners)}
    fixed = defaultdict(list)
    for spec in args.fixed_bank:
        row, name = spec.split("=", 1)
        row, path = int(row), Path(name)
        require(0 <= row < len(bodies), "fixed bank row")
        lines = path.read_text().splitlines()
        require(lines[0] == "corner_rank\tgoal_frame\tmoves_to_goal", "fixed bank header")
        bank = {}
        for line in lines[1:]:
            k, g, w = line.split()
            k, g = int(k), int(g)
            require(0 <= k < len(corners) and 0 <= g < len(frames) and k not in bank, "fixed bank index")
            bank[k] = (g, w)
        fixed[bodies[row]].append((row, path, bank))
        tracked.append(path)
    matches, fresh = [], []
    for key, r in incoming.items():
        x = bytes.fromhex(r["state"])
        cx = canonical(x)
        hits = set()
        bank_hits = set()
        for p, c in ACTIONS:
            image = transform(x, p, c)
            for name, row, corner, word in explicit.get(image, ()):
                require(check(corners[corner] + bodies[row], [int(v, 16) for v in word]) in frames,
                        "explicit replay")
                hits.add((name, row, corner, word))
            for row, path, bank in fixed.get(image[24:], ()):
                corner = corner_ids.get(image[:24])
                if corner in bank:
                    goal, word = bank[corner]
                    require(len(word) <= 23 and check(image, [int(v,16) for v in word]) == frames[goal],
                            "fixed bank replay")
                    bank_hits.add((str(path), row, corner))
        flags = dict(baseline=key in baseline, complete_body=cx[24:] in bodies_done,
                     known=cx in known, residual_final=key in final, explicit=sorted(hits),
                     fixed_bank=sorted(bank_hits))
        matches.append(dict(index=r["index"], sha256=key, **flags))
        if not any(flags.values()):
            fresh.append(r)
    report = dict(input_count=len(incoming), baseline_count=len(baseline),
                  by_length=dict(sorted(Counter(r["length"] for r in incoming.values()).items())),
                  fresh_vs_named=len(fresh), matches=matches,
                  hashes={str(p):sha(p.read_bytes()) for p in tracked},
                  scope="Only named full-state inventories are reconciled. Other historical partials may overlap.")
    (args.out/"audit.json").write_text(json.dumps(report, indent=2) + "\n")
    (args.out/"fresh.json").write_text(json.dumps(fresh, indent=2) + "\n")
    if args.lean:
        from emit_lift78 import emit
        namespace = "Batch" + sha(args.input.read_bytes())[:12]
        ordered = sorted(fresh, key=lambda r:r["index"])
        dest = args.out / namespace
        dest.mkdir(exist_ok=False)
        parts = []
        for i in range(0, len(ordered), 6):
            part = dest / f"Part{i//6}.lean"
            part.write_text(emit(ordered[i:i+6], i//6).replace("Lift78", namespace))
            parts.append(part)
        if args.check_lean:
            env = dict(os.environ)
            env["PATH"] = "/private/tmp/fto-lean-4.37.1/bin:" + env["PATH"]
            checks = []
            for part in parts:
                tic = time.monotonic()
                p = subprocess.run(["lake", "env", "lean", "-j1", str(part.resolve())],
                                   cwd=ROOT/"lean", env=env, text=True, capture_output=True)
                require(p.returncode == 0 and "sorryAx" not in p.stdout + p.stderr,
                        str(part) + ": " + p.stdout + p.stderr)
                checks.append(dict(file=part.name, sha256=sha(part.read_bytes()),
                                   seconds=round(time.monotonic()-tic, 3), output=p.stdout.strip()))
            (args.out/"lean-audit.json").write_text(json.dumps(checks, indent=2) + "\n")
    print("Replayed", len(incoming), "fresh versus named inventories", len(fresh))

if __name__ == "__main__":
    main()
