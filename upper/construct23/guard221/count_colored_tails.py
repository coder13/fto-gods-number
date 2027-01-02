"""Audit colored-body stabilizers from the existing corner certificate.

Usage: python3 count_colored_tails.py MODEL_JSON MULTI_LEAN BANK_GZ
Only the 26 pinned entrances and costs through 21 are examined.
"""
import ast
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

model_path, lean_path, bank_path = map(Path, sys.argv[1:])
model = json.loads(model_path.read_text())
moves = [bytes.fromhex(m) for m in model["moves"]]
solved = bytes.fromhex(model["solved"])
src = lean_path.read_text()
entries = [ast.literal_eval("[" + v + "]")
           for v in re.findall(r"^  \(\[([0-9,]+)\], ⟨false,", src, re.M)]


def play(s, word):
    for m in word:
        s = bytes(s[i] for i in moves[m])
    return s


def pull(word):
    p = bytes(range(60))
    for m in word:
        p = bytes(p[i] for i in moves[m])
    return p


def undo(word):
    return [m ^ 8 for m in reversed(word)]


with gzip.open(bank_path, "rt") as f:
    solutions = json.load(f)["solutions"]
tails = []
for w in solutions.values():
    v = undo([int(c, 16) for c in w])
    if len(v) > 21 - min(map(len, entries)):
        continue
    p = pull(v)
    assert bytes(solved[i] for i in p)[24:] == solved[24:]
    tails.append((v, p))

bank_src = (lean_path.parent / "GuardExpandedCornerFamily.lean").read_text()
a = bank_src.index("[", bank_src.index("def words :"))
b = bank_src.index("\n]", a) + 2
base_words = ast.literal_eval(bank_src[a:b])
baseline = {}
best = {}
labelled = set()
slice_best = {}
slice_examples = {}
edge_varying = set()
colored_only = 0
witnesses = {}
per_entry = []
for entry in entries:
    u = play(solved, entry)
    local = {}
    for v in base_words:
        if len(entry) + len(v) <= 21:
            s = play(u, v)
            baseline[s] = min(baseline.get(s, 99), len(entry) + len(v))
    # All pinned entries have side=false. This weaker guard preserves
    # only that side; edges and the opposite centers may vary.
    slots = [45,46,47,48,49,50,54,55,56,57,58,59]
    accepted = 0
    for v, p in tails:
        cost = len(entry) + len(v)
        if cost > 21:
            continue
        s = bytes(u[i] for i in p)
        if all(s[i] == u[i] for i in slots):
            if s[24:36] != u[24:36]:
                edge_varying.add(s)
            if cost < slice_best.get(s, 99):
                slice_best[s] = cost
                if s[36:] != u[36:] and len(slice_examples) < 8:
                    slice_examples[s] = {"entry": entry, "tail": v, "cost": cost,
                                         "state": s.hex()}
        if s[24:] != u[24:]:
            continue
        accepted += 1
        if p[24:] == bytes(range(24, 60)):
            labelled.add(s)
        if p[24:] != bytes(range(24, 60)):
            colored_only += 1
            if s not in witnesses or cost < witnesses[s]["cost"]:
                assert play(solved, entry + v) == s
                assert play(s, undo(entry + v)) == solved
                witnesses[s] = {"entry": entry, "tail": v, "cost": cost,
                                "state": s.hex()}
        local[s] = min(local.get(s, 99), cost)
        best[s] = min(best.get(s, 99), cost)
    per_entry.append({"entry": entry, "accepted_tails": accepted,
                      "distinct_states": len(local)})

bases = [play(solved, e) for e in entries]
group = [tuple(bytes.fromhex(x) for x in g) for g in model["group"]]
assert all(set(p[24:]) == set(range(24, 60)) and
           set(p) == set(c) == set(range(60)) for p, c in group)
images = {bytes(c[s[p[i]]] for i in range(24, 60))
          for s in bases for p, c in group}
assert len(images) == len(bases) * len(group)
assert {s[24:] for s in best} == {s[24:] for s in bases}
union = dict(baseline)
for s, cost in best.items():
    union[s] = min(union.get(s, 99), cost)
new = set(best) - set(baseline)
examples = sorted((witnesses[s] for s in new if s in witnesses),
                  key=lambda w: (w["cost"], w["state"]))[:8]
print(json.dumps({
    "model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
    "bank_sha256": hashlib.sha256(bank_path.read_bytes()).hexdigest(),
    "entries": len(entries), "eligible_bank_tails": len(tails),
    "colored_nonlabelled_tail_uses": colored_only,
    "baseline_states": len(baseline), "bank_states": len(best),
    "labelled_fixed_bank_states": len(labelled),
    "colored_only_beyond_labelled_bank": len(set(best) - labelled),
    "colored_only_beyond_labelled_and_original": len(set(best) - labelled - set(baseline)),
    "colored_only_beyond_labelled_costs": dict(sorted(Counter(best[s] for s in set(best) - labelled).items())),
    "additional_states": len(new),
    "additional_costs": dict(sorted(Counter(best[s] for s in new).items())),
    "slice_guard_union_with_previous_states": len(set(slice_best) | set(union)),
    "slice_guard_distinct_states": len(slice_best),
    "slice_guard_edge_varying_states": len(edge_varying),
    "slice_guard_distinct_bodies": len({s[24:] for s in slice_best}),
    "slice_guard_costs": dict(sorted(Counter(slice_best.values()).items())),
    "slice_guard_beyond_body_and_original": len(set(slice_best) - set(union)),
    "slice_examples": list(slice_examples.values()),
    "union_states": len(union),
    "union_costs": dict(sorted(Counter(union.values()).items())),
    "union_at_most_20": sum(d <= 20 for d in union.values()),
    "distinct_body_images": len(images),
    "union_distinct_full_state_images": len(set(best) | set(baseline)) * len(group),
    "additional_distinct_full_state_images": len(new) * len(group),
    "per_entry": per_entry, "examples": examples,
    "scope": "Native fixed-frame colored-body replay; no external overlap or full slice claim."
}, indent=2))
