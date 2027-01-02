"""Exact small access test for priced nonidentity corner-bank extensions."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "lower/h200"
sys.path.insert(0, str(DATA))
from model import moves, play, solved, step
from global_checker_route import A, B
from global_checker_guard_slice_seeds import S


def main():
    source = DATA / "center-fibers-audit/near-body-route-capacity.json"
    manifest = DATA / "results/global-checker-guard-selected-slices.json"
    assert sha256(source.read_bytes()).hexdigest() == (
        "f01247c93fdc2dbbc9f4ffcf42c782567c541d12ff60163d5c4bddd22daa10d3")
    anchors = json.loads(source.read_text())["correction_witnesses"]
    manifest_rows = json.loads(manifest.read_text())["rows"]
    targets = {bytes.fromhex(o["representative"]): i
               for i, o in enumerate(o for r in manifest_rows for o in r["color_orbits"])}
    assert all(r["side"] == 0 for r in manifest_rows)
    a = [(m,) for f in A for m in (f, f+8)]
    b = [(m,) for f in B for m in (f, f+8)]
    left, right = [()] + a, [()] + b
    tested, hits = Counter(), Counter()
    states = set()
    for i, row in enumerate(anchors):
        if row["cost"] not in (8, 9):
            continue
        x = bytes.fromhex(row["corner"]) + step(solved, moves[0])[24:]
        for u in left:
            for m in b:
                for n in a:
                    for v in right:
                        cost = row["cost"] + len(u) + 2 + len(v)
                        if cost > 11:
                            continue
                        y = play(x, u+m+n+v)
                        tested[(row["cost"], cost)] += 1
                        rid = targets.get(bytes(y[j] for j in S[0]))
                        if rid is not None:
                            hits[rid] += 1
                            states.add(y)
    out = dict(source_sha256=sha256(source.read_bytes()).hexdigest(),
               manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
               tested_words=sum(tested.values()), by_cost={str(k):v for k,v in sorted(tested.items())},
               matching_words=sum(hits.values()), distinct_matching_states=len(states),
               scope="Six fixed cost-8/9 anchors, all B-then-A two-turn middles, "
                     "at most one turn on each end, total charged cost <=11. "
                     "The checked nonidentity corner bank starts at 12, so this "
                     "is the access range for attaching it within 23. "
                     "No normalization, cancellation, other anchors, or longer routes tested.")
    (HERE / "mixed_corner_access.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
