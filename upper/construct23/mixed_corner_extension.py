"""Price labelled-body-fixed corner loops on the frozen mixed-route examples.

Outputs a compact witness index. Does not claim coverage beyond these states.
Run from any directory with Python 3.
"""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lower/h200"))
from model import frames, identity, play, undo
from extend23 import check

BASE = ROOT / "lower/h200/center-fibers-audit"
SURVEY = BASE / "short-anchor-survey.json"
BANK = BASE / "corner-certificate.json.gz"
HASHES = {
    SURVEY: "f5a0f069ddf2fab2ecb864336af8e0797596c41efa5f484718301a6fc7cc2949",
    BANK: "3d775ec2b4a78e76f87546c68b512149c12b4ae8838c904c803907c31c9d6912",
}


def main():
    for path, digest in HASHES.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    rows = json.loads(SURVEY.read_text())["slices"]
    with gzip.open(BANK, "rt") as f:
        bank = json.load(f)["solutions"]
    loops = []
    for corner, word in sorted(bank.items()):
        w = [int(c, 16) for c in word]
        p = play(identity, w)
        if p[24:] == identity[24:]:
            loops.append((corner, w))
    assert len({play(identity, w)[:24] for _, w in loops}) == len(loops)

    states = {}
    bodies = set()
    source_states = {bytes.fromhex(r["example"]["state"]) for r in rows if r["example"]}
    incidences = 0
    samples = 0
    by_source = {}
    for row in rows:
        if not row["example"]:
            continue
        x = bytes.fromhex(row["example"]["state"])
        sol = [int(c, 16) for c in row["example"]["solution"]]
        goal = play(x, sol)
        assert goal in frames and len(sol) <= 21
        count = 0
        for corner, w in loops:
            if len(w) + len(sol) > 23:
                continue
            y = play(x, w)
            route = undo(w) + sol
            assert y[24:] == x[24:] and play(y, route) == goal
            count += 1
            incidences += 1
            bodies.add(y[24:])
            # Independent geometric replay on deterministic, spread-out controls.
            if count <= 2 or (count % 257 == 0):
                assert check(y, route, 23) == goal
                samples += 1
            old = states.get(y)
            candidate = (len(route), row["slice"], corner)
            if old is None or candidate < old:
                states[y] = candidate
        by_source[row["slice"]] = count
    summary = {
        "source_sha256": {p.name: h for p, h in HASHES.items()},
        "labelled_body_fixed_bank_entries": len(loops),
        "loop_cost_histogram": dict(sorted(Counter(len(w) for _, w in loops).items())),
        "incidences": incidences,
        "distinct_full_states": len(states),
        "distinct_raw_bodies": len(bodies),
        "overlap_original_examples": len(set(states) & source_states),
        "outside_original_examples": len(set(states) - source_states),
        "independent_geometric_controls": samples,
        "by_source": by_source,
        "scope": "Exact raw states for the 24 frozen example endpoints only. "
        "No symmetry quotient, other-bank novelty, full slice or global coverage claim.",
    }
    out = Path(__file__).with_name("mixed_corner_extension.json")
    out.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
