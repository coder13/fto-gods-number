"""Audit a frozen partial fixed-body receipt bank without launching search."""
import argparse
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
D = Path(__file__).with_name("body307-audit")
sys.path[:0] = [str(ROOT / "upper/construct23/residual23"), str(ROOT / "lower/h200")]
from model import corner_tree, frames, play, solved
from finalize import canonical
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(b):
    return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bank", type=Path, default=D/"words-10748.tsv")
    ap.add_argument("--out", type=Path, default=D)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    path = ROOT / "lower/h200/results/global-return-gaps.tsv"
    rows = [l.split() for l in path.read_text().splitlines()]
    bodies = [bytes.fromhex(r[0]) for r in rows]
    corners = sorted(corner_tree())
    corner_ids = {x: i for i,x in enumerate(corners)}
    assert len(corner_ids) == len(corners) == 11520
    body_ids = defaultdict(list)
    for i,b in enumerate(bodies):
        body_ids[b].append(i)
    base = corners[0] + bodies[307]
    # Map each fixed-body corner into every matching named row, retaining
    # the full transporter. Edge equality alone is insufficient.
    transports = []
    for p,c in ACTIONS:
        image = transform(base,p,c)
        for r in body_ids.get(image[24:], []):
            perm = [corner_ids[bytes(c[x[p[j]]] for j in range(24))] for x in corners]
            transports.append((r,perm))
    stabilizers = sum(r == 307 for r,_ in transports)
    assert stabilizers > 0
    seen = {}
    file = args.bank
    for line in file.read_text().splitlines():
        if line.startswith("corner_rank"):
            continue
        k,g,w = line.split()
        k,g = int(k),int(g)
        assert 0 <= k < 11520 and k not in seen and len(w) <= 23
        assert play(corners[k]+bodies[307], [int(v,16) for v in w]) == frames[g]
        seen[k] = (g,w)
    # Deterministically spread geometric checks across the complete bank.
    sample = sorted(seen)[::max(1,len(seen)//64)][:64]
    for k in sample:
        g,w = seen[k]
        assert check(corners[k]+bodies[307], [int(v,16) for v in w]) == frames[g]
    named = defaultdict(set)
    files = sorted((ROOT/"upper/construct23").glob("*_hits.tsv"))
    files += [ROOT/"upper/construct23"/n for n in ("wave_direct.tsv","wave_gaps.tsv","extend_gaps.tsv")]
    target_by_row = defaultdict(set)
    for row,perm in transports:
        for k,v in enumerate(perm):
            target_by_row[row].add(v)
    for f in files:
        for line in f.read_text().splitlines():
            if not line.strip(): continue
            r,k,w = line.split()[:3]
            r,k = int(r),int(k)
            if k in target_by_row.get(r, ()):
                assert len(w) <= 23
                assert play(corners[k]+bodies[r], [int(v,16) for v in w]) in frames
                named[r,k].add(f.name)
    mapped = {k for r,perm in transports for k,v in enumerate(perm) if (r,v) in named}
    # A named hit on an image is a valid solution under the certified
    # symmetry action. Count in the fixed frame, not as free orbit mass.
    all_corners = set(range(11520))
    remaining = sorted(all_corners - set(seen) - mapped)
    result = dict(source_sha256=sha(file.read_bytes()), body_row=307,
        native_replayed=len(seen), geometric_sample=len(sample),
        matching_body_transports=len(transports), stabilizer=stabilizers,
        matching_rows=sorted({r for r,_ in transports}),
        named_additional_corners=len(mapped-set(seen)),
        covered_fixed_frame=len(set(seen)|mapped), remaining=remaining,
        length_histogram=dict(sorted(Counter(len(w) for _,w in seen.values()).items())),
        inventory_hashes={str(f.relative_to(ROOT)):sha(f.read_bytes()) for f in files},
        scope="Fixed body 307 only. Native replay of all frozen words, geometric replay of 64 spread samples and native replay of matched named receipts. No global coverage claim.")
    (args.out/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k not in ("inventory_hashes","remaining")})
    print("remaining",len(remaining),remaining[:30])

if __name__ == "__main__":
    main()
