"""Bounded native audit of B09ShortHeads and its overlap with B09Product."""
from pathlib import Path
import contextlib
import io
import runpy

with contextlib.redirect_stdout(io.StringIO()):
    d = runpy.run_path(str(Path(__file__).with_name("audit_b09_product.py")))
moves, frame, back = d["moves"], d["frame"], d["back"]
act, group, slots, palette = d["act"], d["group"], d["slots"], d["palette"]
canonical = d["canonical"]
heads = [(6,5,6,8,11,5) + a + (0,) + b + (8,4,10,0)
         for a in ((7,12), (12,7)) for b in ((6,3), (3,6))]
assert all(len(h) == 15 for h in heads)
seen = dict(d["seen"])
frontier = [p for p, w in seen.items() if len(w) == 5]
for p in frontier:
    for m in d["alphabet"]:
        q = bytes(p[i] for i in moves[m])
        if q not in seen:
            seen[q] = seen[p] + (m,)

def pull(w, i):
    for m in reversed(w):
        i = moves[m][i]
    return i

classes = set()
prices = {}
per_head = []
for h in heads:
    sites = [pull(back(h), i) for i in range(60)]
    local = set()
    for perm, w in seen.items():
        raw = bytes(frame[perm[i]] for i in sites)
        selected = act(raw, group[565])
        assert bytes(selected[i] for i in slots) == palette
        if len(w) <= 1:
            assert d["run"](raw, h + back(w)) == frame
        key = canonical(selected)
        local.add(key)
        prices[key] = min(prices.get(key, 22), len(h) + len(w))
    per_head.append(len(local))
    classes.update(local)
print("B action depth-6 layer:", sum(len(w) == 6 for w in seen.values()))
print("B actions through 6:", len(seen))
print("Per-head classes:", per_head)
print("Union classes:", len(classes))
print("Overlap with B09Product:", len(classes & d["canon"]))
print("Additional vs B09Product:", len(classes - d["canon"]))
print("Overlap with earlier five:", len(classes & d["old"]))
print("Overlap with B03 orbit:", len(classes & d["b03_orbit"]))
from collections import Counter
print("Minimum exhibited cost histogram:", dict(sorted(Counter(prices.values()).items())))
