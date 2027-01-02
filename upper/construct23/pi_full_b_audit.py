"""Pi independent audit of ad837699 / 04d11a4b.

Run from any directory: python3 -B upper/construct23/pi_full_b_audit.py
Add --check-b to rebuild the bounded 933,120-state native B table.
The native corpus, physical model, and legal-product count are computational
premises. PiFullBCount.lean checks arithmetic and a conditional counting lemma.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / "lower" / "h200"
sys.path.insert(0, str(NATIVE))

from global_checker_checkpoint_capacity import shortlex_prefix_counts
from model import frames, group_actions, identity, moves, step


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-b", action="store_true")
    args = parser.parse_args()
    data = json.loads((NATIVE / "center-fibers-audit" /
                       "full-b-costed-access-capacity.json").read_text())
    hist = {int(k): v for k, v in data["b_histogram"].items()}
    assert sum(hist.values()) == 933120 and max(hist) == 11
    if args.check_b:
        from global_checker_route import B, End
        assert Counter(End(B).depth) == hist
    filtered = shortlex_prefix_counts(18)
    assert filtered == data["shortlex_cumulative"]
    group = group_actions()
    assert len(group) == 576
    for p, c in group:
        assert sorted(p) == sorted(c) == list(identity)
        inv = bytes(p.index(i) for i in identity)
        assert {step(inv, step(m, p)) for m in moves} == set(moves)
        assert {bytes(c[f[p[i]]] for i in identity) for f in frames} == set(frames)
    population = 11520 * (479001600 // 2) * 369600**2
    assert population == data["universe"]
    for budget in (21, 22, 23):
        bound = len(group) * sum(n * filtered[budget-5-d]
                                  for d, n in hist.items() if budget >= 5+d)
        row = next(r for r in data["shortlex_budgets"] if r["budget"] == budget)
        assert bound == row["upper"]
        print(f"{budget}: {bound} ({100 * bound / population:.8f}%)")
    print("Scope: fixed head/B/tail, literal charge, paired images; "
          "native census and physical linkage remain premises.")


if __name__ == "__main__":
    main()
