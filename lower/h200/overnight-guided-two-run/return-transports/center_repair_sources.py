"""Find additional center-only source palettes using same-side one-move routes.

Each source palette stands for an entire unpriced slice. This is a projected
repair of the missing palettes, not a physical solution or a cost estimate.
"""
from collections import Counter, deque
from pathlib import Path
import json, os, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, group_actions
from global_checker_guard_slice_seeds import S, inv

t = time.monotonic()
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
native = json.loads((root/"center-source-cover.json").read_text())["targets"]
targets = [r["slice"] for r in native if r["unowned"]]
assert len(targets) == 18 and all(native[s]["unowned"] == 48 for s in targets)
target_bit = {s: 1 << i for i, s in enumerate(targets)}
owners = {}
for p, c in group_actions():
    if p[S[0][0]] not in S[0]:
        continue
    hp = inv(p)
    for m in moves:
        pos = tuple(m[hp[j]] for j in S[0])
        assert set(pos) == set(S[0])
        for s in targets:
            source = {pos[j]: c[named[s][j]] for j in range(12)}
            pal = bytes(source[j] for j in S[0])
            assert Counter(pal) == Counter(named[s])
            owners[pal] = owners.get(pal, 0) | target_bit[s]

by_mask = {}
for pal, mask in owners.items():
    if mask not in by_mask or pal < by_mask[mask]:
        by_mask[mask] = pal
all_bits = (1 << len(targets)) - 1
# Remove masks contained in another available mask.
sup = bytearray(all_bits + 1)
for mask in by_mask:
    sup[mask] = 1
for bit in range(len(targets)):
    step = 1 << bit
    for base in range(0, all_bits + 1, 2*step):
        for j in range(step):
            sup[base+j] |= sup[base+step+j]
maximal = []
for mask in by_mask:
    if all(not sup[mask | (1 << b)] for b in range(len(targets)) if not mask >> b & 1):
        maximal.append(mask)

distance = bytearray([255]) * (all_bits + 1)
parent = {}
distance[0] = 0
q = deque([0])
while q and distance[all_bits] == 255:
    m = q.popleft()
    for add in maximal:
        nxt = m | add
        if distance[nxt] == 255:
            distance[nxt] = distance[m] + 1
            parent[nxt] = (m, add)
            q.append(nxt)
assert distance[all_bits] < 255
chosen = []
m = all_bits
while m:
    m, add = parent[m]
    chosen.append(dict(palette=by_mask[add].hex(),
                       targets=[s for s in targets if add & target_bit[s]]))
chosen.reverse()
out = dict(scope="Minimum additional source palettes for the restricted same-side "
                 "one-move center projection only. Each source is an entire unpriced slice. "
                 "Swap-plus-kernel routes may reduce the minimum further.",
           target_slices=targets, candidate_palettes=len(owners), distinct_masks=len(by_mask),
           maximal_masks=len(maximal), minimum_sources=distance[all_bits], example=chosen,
           seconds=time.monotonic()-t)
(root/"center-repair-sources.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
