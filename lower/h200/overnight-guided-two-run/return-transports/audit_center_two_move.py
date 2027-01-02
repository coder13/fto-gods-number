"""Physical 60-site center replay for the selected two-move source slices."""
from collections import Counter, defaultdict
from pathlib import Path
import json, os, struct, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import solved, moves, identity, step, group_actions
from global_checker_guard_slice_seeds import S, inv, transform

started = time.monotonic()
report = json.loads((root/"center-two-move-cover.json").read_text())
sources = [r["source_rank"] for r in report["greedy"]]
mixed = "--mixed" in sys.argv
if mixed:
    sources = [3258, 2303]
prefix = "center-mixed-move" if mixed else "center-two-move"
caps = {r: (1 if mixed and r == 3258 else 2) for r in sources}
assert len(sources) == 2
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
colors0, colors1 = (39, 40, 42, 43), (36, 37, 38, 41)
def decode(r, colors):
    return bytes(colors[(codes[r] >> (2*i)) & 3] for i in range(12))

plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
holes = json.loads((root/"center-source-cover.json").read_text())["targets"]
wanted = defaultdict(list)
for row in holes:
    for r in row["unowned_ranks"]:
        wanted[decode(r, colors1)].append((row["slice"], r))
all_holes = {h for values in wanted.values() for h in values}
assert len(all_holes) == 864

words = {identity[36:]: ((), identity)}
def add(word, p):
    words.setdefault(p[36:], (word, p))
for i, a in enumerate(moves):
    add((i,), a)
for i, a in enumerate(moves):
    for j, b in enumerate(moves):
        add((i, j), step(a, b))
assert len(words) == 225
group = [(inv(p), inv(c)) for p, c in group_actions()]
found = {}
for r in sources:
    fixed = dict(zip(S[0], decode(r, colors0)))
    for gi, (hp, hc) in enumerate(group):
        for word, perm in words.values():
            if len(word) > caps[r]:
                continue
            pos = [perm[hp[j]] for j in range(60)]
            swap = set(pos[j] for j in S[1]) == set(S[0])
            if swap:
                before = bytes(hc[fixed[pos[j]]] for j in S[1])
                candidates = wanted.get(before, ())
            else:
                assert set(pos[j] for j in S[0]) == set(S[0])
                after = bytes(hc[fixed[pos[j]]] for j in S[0])
                candidates = ((s, q) for s, q in all_holes if named[s] == after)
            for s, q in candidates:
                key = s, q
                if key in found and len(found[key]["word"]) <= len(word):
                    continue
                x = bytearray(solved)
                for j, v in fixed.items():
                    x[j] = v
                target0, target1 = named[s], decode(q, colors1)
                free_target = S[0] if swap else S[1]
                free_colors = target0 if swap else target1
                for j, v in zip(free_target, free_colors):
                    x[pos[j]] = hc.index(v)
                assert Counter(x[j] for j in S[1]) == Counter({v: 3 for v in colors1})
                z = transform(step(bytes(x), perm), hp, hc)
                assert bytes(z[j] for j in S[0]) == target0
                assert bytes(z[j] for j in S[1]) == target1
                found[key] = dict(source_rank=r, symmetry=gi, word=word,
                                  source_opposite=bytes(x[j] for j in S[1]).hex())
assert set(found) == all_holes
with (root/(prefix+"-witnesses.tsv")).open("w") as f:
    for (s, q), row in sorted(found.items()):
        f.write("\t".join(map(str, (s, q, row["source_rank"], row["symmetry"],
            "".join(format(m, "x") for m in row["word"]) or "-",
            row["source_opposite"])))+"\n")
out = dict(scope="Physical center-site replay only. Source slices must be "
                 "proved on full states independently.",
           sources=sources, source_max_tail_cost=caps, checked=len(found),
           targets_per_source=dict(Counter(r["source_rank"] for r in found.values())),
           tail_cost_hist=dict(sorted(Counter(len(r["word"]) for r in found.values()).items())),
           seconds=time.monotonic()-started)
(root/(prefix+"-audit.json")).write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
