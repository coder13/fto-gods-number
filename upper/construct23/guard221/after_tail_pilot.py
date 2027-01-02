"""Check a charged final move after a shared tail, against frozen literal banks."""
import contextlib
import gzip
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
import runpy
import sys

model, entries, bank, previous = map(Path, sys.argv[1:])
# Rebuild the exact local baseline with the same pinned inputs.
saved = sys.argv
sys.argv = [saved[0], str(model), str(entries), str(bank)]
with contextlib.redirect_stdout(io.StringIO()):
    old = runpy.run_path(str(Path(__file__).with_name("count_colored_tails.py")))
sys.argv = saved
baseline = set(old["slice_best"]) | set(old["union"])
raw = previous.read_bytes()
assert len(raw) % 60 == 0
baseline.update(raw[i:i+60] for i in range(0, len(raw), 60))
moves, solved = old["moves"], old["solved"]
entrances = old["entries"]
slots = [45,46,47,48,49,50,54,55,56,57,58,59]
best = {}
for u in entrances:
    start = old["play"](solved, u)
    for v, p in old["tails"]:
        cost = len(u) + len(v) + 1
        if cost > 21:
            continue
        middle = bytes(start[i] for i in p)
        for m, q in enumerate(moves):
            end = bytes(middle[i] for i in q)
            if any(end[i] != start[i] for i in slots):
                continue
            if end not in best or cost < best[end][0]:
                best[end] = (cost, u, v, m)
new = set(best) - baseline
examples = []
for s in sorted((s for s in new if len(best[s][2]) > 0), key=lambda s: (best[s][0], s))[:8]:
    cost, u, v, m = best[s]
    w = u + v + [m]
    assert old["play"](solved, w) == s
    assert old["play"](s, old["undo"](w)) == solved
    examples.append(dict(entry=u, tail=v, last=m, cost=cost, state=s.hex()))
print(json.dumps(dict(
    previous_sha256=hashlib.sha256(raw).hexdigest(),
    baseline_states=len(baseline), distinct_states=len(best),
    new_vs_baseline=len(new),
    new_costs=dict(sorted(Counter(best[s][0] for s in new).items())),
    new_bodies=len({s[24:] for s in new} - {s[24:] for s in baseline}),
    examples=examples,
    scope="Literal states only. One final move after the pinned corner tail; no global novelty claim."
), indent=2))
