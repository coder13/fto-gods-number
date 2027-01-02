"""Measure two archived B-block entries using their exact internal distances."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_route import B, End
from global_checker_interleaved_fiber import inv
from model import frames, identity, play, step, undo
from extend23 import check

A = (0, 1, 2, 5)


def entry(token, variant, physical=True):
    n = token >> 60
    frame = (token & ((1 << 60)-1)) >> (4*n)
    assert 2 <= n <= 13 and frame < 12 and 0 <= variant < 128
    m = (A if variant < 64 else B)[(variant//8) % 4] + 8*((variant//32) % 2)
    k = A[variant % 4] + 8*((variant//4) % 2)
    forward = [(token >> (4*j)) & 15 for j in range(n-1, 1, -1)] + [m, k]
    x = play(frames[frame], forward)
    solution = undo(forward)
    if physical:
        check(x, solution, 13)
    else:
        assert play(x, solution) in frames
    return x, solution


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts", type=Path, default=HERE.parent /
                        "results/family-wave/mixed-aligned/receipts.tsv")
    parser.add_argument("--limit", type=int, default=4)
    args = parser.parse_args()
    assert args.limit > 0
    group = End(B)
    core_idx = {p[:24]: i for i, p in enumerate(group.core)}
    trit_idx = {p[24:36]: i for i, p in enumerate(group.trit)}
    assert len(core_idx) == 11520 and len(trit_idx) == 81
    assert all(p[24:36] == identity[24:36] for p in group.core)
    assert all(p[:24] == identity[:24] for p in group.trit)
    rows = []
    seen_actions = set()
    rng = random.Random(20270102)
    with args.receipts.open() as f:
        for line in f:
            t, v, u, w, raw = line.split()
            if raw in seen_actions:
                continue
            seen_actions.add(raw)
            x, sx = entry(int(t), int(v))
            y, sy = entry(int(u), int(w))
            h = bytes.fromhex(raw)
            assert step(x, h) == y
            c, j = core_idx[h[:24]], trit_idx[h[24:36]]
            assert step(group.core[c], group.trit[j]) == h
            ci, tj = inv(group.core[c]), inv(group.trit[j])
            rc = [core_idx[step(ci, p)[:24]] for p in group.core]
            rt = [trit_idx[step(tj, p)[24:36]] for p in group.trit]
            assert len(set(rc)) == 11520 and len(set(rt)) == 81
            hist = Counter()
            counts = {d: [0, 0, 0, 0] for d in (21, 23)}
            samples = set(rng.sample(range(933120), 16))
            replays = 0
            for i in range(933120):
                a, b = divmod(i, 81)
                relative = 81*rc[a] + rt[b]
                cost0 = len(sx) + group.depth[i]
                cost1 = len(sy) + group.depth[relative]
                best = min(cost0, cost1)
                hist[best] += 1
                for d, row in counts.items():
                    row[0] += cost0 <= d
                    row[1] += cost1 <= d
                    row[2] += cost0 <= d and cost1 <= d
                    row[3] += best <= d
                if i in samples and best <= 23:
                    target = step(step(x, group.core[a]), group.trit[b])
                    if cost0 <= cost1:
                        solution = undo(group.path(i)) + sx
                    else:
                        solution = undo(group.path(relative)) + sy
                    check(target, solution, 23)
                    replays += 1
            assert sum(hist.values()) == 933120
            assert len(samples) == 16
            budgets = {}
            for d, (a, b, both, union) in counts.items():
                assert union == a+b-both
                budgets[str(d)] = dict(first=a, second=b, overlap=both,
                                       union=union, holes=933120-union)
            rows.append(dict(entry_costs=[len(sx), len(sy)],
                relative_action=raw, budgets=budgets,
                best_cost_histogram=dict(sorted(hist.items())),
                sample_replays=replays))
            if len(rows) == args.limit:
                break
    print(json.dumps(dict(scope="Exact union within each archived B block, "
        "using only the two supplied entry words and B-only tails.",
        receipts_sha256=sha256(args.receipts.read_bytes()).hexdigest(),
        blocks=rows), indent=2))


if __name__ == "__main__":
    main()
