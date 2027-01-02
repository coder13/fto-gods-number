"""Exact paired-symmetry overlap for the 29 certified corner bases.

The body orbit index avoids canonicalizing unrelated frozen inventory rows.
This is native orbit accounting; Lean proves the physical family separately.
"""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "lower/h200"
sys.path.insert(0, str(DATA))
from model import group_actions, identity, play, tables


def apply(x, p, c):
    return bytes(c[x[i]] for i in p)


def inverse(p):
    return bytes(p.index(i) for i in range(60))


def main():
    start = time.monotonic()
    # Checks paired bijections, goal/move conjugacy and generator action data.
    tables()
    group = group_actions()
    assert all(set(p[24:]) == set(range(24,60)) for p,c in group)
    with open(DATA / "center-fibers-audit/short-anchor-survey.json") as f:
        short = json.load(f)["slices"]
    bases = [(bytes.fromhex(r["example"]["state"]),len(r["example"]["solution"]))
             for r in short]
    with gzip.open(HERE / "long_middle_receipts.jsonl.gz","rt") as f:
        long_rows = [json.loads(line) for line in f]
    bases += [(bytes.fromhex(r["state"]),r["cost"]) for r in long_rows if r["cost"] <= 11]
    assert len(bases) == 29
    with gzip.open(DATA / "center-fibers-audit/corner-certificate.json.gz","rt") as f:
        words = json.load(f)["solutions"].values()
    loops = []
    for text in words:
        w = tuple(int(c,16) for c in text)
        if len(w) <= 15 and play(identity,w)[24:] == identity[24:]:
            loops.append(w)
    assert len(loops) == 1326

    inverses = [(inverse(p),inverse(c)) for p,c in group]
    body_lookup = {}
    canonical = []
    for x,d in bases:
        images = [apply(x,p,c)[24:] for p,c in group]
        minimum = min(images)
        minimizers = [group[i] for i,b in enumerate(images) if b == minimum]
        canonical.append((minimum,minimizers))
        for i,b in enumerate(images):
            body_lookup.setdefault(b, (len(canonical)-1, inverses[i]))
    def key(x):
        hit = body_lookup.get(x[24:])
        if hit is None:
            return None
        i,(p,c) = hit
        y = apply(x,p,c)
        assert y[24:] == bases[i][0][24:]
        b, actions = canonical[i]
        return b, min(apply(y,p,c)[:24] for p,c in actions)

    raw = set()
    for x,d in bases:
        for w in loops:
            if d+len(w) <= 23:
                y = play(x,w)
                assert y[24:] == x[24:]
                raw.add(y)
    assert len(raw) == 8215
    orbits = {key(y) for y in raw}
    assert None not in orbits
    with gzip.open(DATA / "results/global-checker-guard-slice-witnesses.tsv.gz","rt") as f:
        frozen = {bytes.fromhex(line.split()[1]) for line in f}
    long = {bytes.fromhex(r["state"]) for r in long_rows}
    frozen_keys = {k for y in frozen if (k := key(y)) is not None}
    long_keys = {k for y in long if (k := key(y)) is not None}
    out = dict(raw_states=len(raw), symmetry_classes=len(orbits),
               body_orbits=len({b for b,_ in canonical}),
               body_stabilizers=[len(a) for _,a in canonical],
               overlap_frozen_classes=len(orbits & frozen_keys),
               overlap_long_pilot_classes=len(orbits & long_keys),
               outside_frozen_and_long_classes=len(orbits-frozen_keys-long_keys),
               seconds=round(time.monotonic()-start,3),
               scope="Exact paired site/color symmetry classes of the 8215 raw "
                     "states, with intersections against the named frozen witness "
                     "bank and long-middle pilot. Other families and the "
                     "three-anchor union are not symmetry-expanded here.")
    (HERE / "corner_symmetry_audit.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))


if __name__ == "__main__":
    main()
