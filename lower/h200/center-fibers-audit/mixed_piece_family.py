"""Count and replay an anchored checkerboard family in full coordinates."""
from collections import Counter
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_route import A, B, End
from model import play, solved, step, undo
from extend23 import check


def main():
    opening = [6, 10, 12]
    anchor = play(solved, opening)
    rng = random.Random(20270102)
    rows = []
    for name, faces in (("A", A), ("B", B)):
        group = End(faces)
        # The core is distinguished by corners, the trit by edges.
        # Thus distinct pairs remain distinct on any legal anchor.
        assert all(p[24:36] == bytes(range(24, 36)) for p in group.core)
        assert all(p[:24] == bytes(range(24)) for p in group.trit)
        assert len({p[:24] for p in group.core}) == 11520
        assert len({p[24:36] for p in group.trit}) == 81
        hist = Counter(group.depth)
        assert sum(hist.values()) == 11520 * 81 and max(hist) == 11
        ids = {0, 933119}
        for d in hist:
            ids.add(next(i for i, v in enumerate(group.depth) if v == d))
        ids.update(rng.randrange(933120) for _ in range(32))
        for i in sorted(ids):
            c, t = divmod(i, 81)
            target = step(step(anchor, group.core[c]), group.trit[t])
            path = group.path(i)
            assert len(path) == group.depth[i] and play(anchor, path) == target
            check(target, undo(path) + undo(opening), 14)
        rows.append(dict(side=name, distinct_states=sum(hist.values()),
                         internal_cost_histogram=dict(sorted(hist.items())),
                         affordable_at_total_budget={
                             str(d): sum(n for cost, n in hist.items()
                                         if cost + len(opening) <= d)
                             for d in (8, 10, 12, 14, 21, 23)},
                         dual_replayed=len(ids)))
    print(json.dumps(dict(anchor="solved followed by moves 6ac",
                          anchor_cost=len(opening), families=rows,
                          scope="Each side separately; no union or global coverage claim."),
                     indent=2))


if __name__ == "__main__":
    main()
