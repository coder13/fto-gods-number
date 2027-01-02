"""Aggregate exact pair coverage across distinct archived B blocks."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from entry_pair_certificate import entry
from global_checker_interleaved_fiber import inv
from global_checker_route import B, End
from model import solved, step


def main():
    source = HERE.parent / "results/family-wave/mixed-aligned/receipts.tsv"
    report = json.loads((HERE / "entry-pair-all-actions.json").read_text())
    assert sha256(source.read_bytes()).hexdigest() == report["receipts_sha256"]
    by_action = {r["relative_action"]: r for r in report["blocks"]}
    assert len(by_action) == len(report["blocks"])
    group = End(B)
    corner = {step(solved, p)[:24]: inv(p) for p in group.core}
    assert len(corner) == 11520
    keys, counts = set(), Counter()
    for line in source.read_text().splitlines():
        t, v, u, w, raw = line.split()
        x, sx = entry(int(t), int(v), physical=False)
        y, sy = entry(int(u), int(w), physical=False)
        row = by_action[raw]
        assert [len(sx), len(sy)] == row["entry_costs"]
        assert step(x, bytes.fromhex(raw)) == y
        # Remove the unique corner action, then minimize over the remaining
        # trits. This identifies the entire B orbit in the fixed frame.
        normalized = step(x, corner[x[:24]])
        assert normalized[:24] == solved[:24]
        key = min(step(normalized, p) for p in group.trit)
        assert key not in keys
        keys.add(key)
        counts[raw] += 1
    assert set(counts) == set(by_action)
    budgets = {}
    for d in ("21", "23"):
        union = sum(n * by_action[h]["budgets"][d]["union"] for h, n in counts.items())
        holes = sum(n * by_action[h]["budgets"][d]["holes"] for h, n in counts.items())
        assert union + holes == len(keys) * 933120
        budgets[d] = dict(covered=union, holes=holes)
    print(json.dumps(dict(receipts_sha256=report["receipts_sha256"],
        distinct_blocks=len(keys), distinct_relative_actions=len(counts),
        population=len(keys)*933120, budgets=budgets,
        scope="Fixed-frame union of the two recorded entry routes and B-only "
              "tails. All input words and block keys checked in the native "
              "model. Representative actions and target samples dual-replayed. "
              "No historical or symmetry-quotient novelty claim."), indent=2))


if __name__ == "__main__":
    main()
