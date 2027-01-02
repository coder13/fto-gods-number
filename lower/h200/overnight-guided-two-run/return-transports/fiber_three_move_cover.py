"""Bound the <=3-move source-fiber cover without a full-state search.

Greedy gives a feasible cover. A feasible integer-scaled set-cover dual gives
a lower bound. Neither assumes the source fibers have been solved.
"""
from collections import Counter, defaultdict
from pathlib import Path
import heapq, json, struct, time

root = Path(__file__).resolve().parent
started = time.monotonic()
words = json.loads((root/"fiber-words-three.json").read_text())
raw = (root/"fiber-neighbors-three.bin").read_bytes()
n, width = 864, len(words)
assert width == 2913 and len(raw) == n*width*10
direct = [struct.unpack_from("<QH", raw, 10*t*width)[0] for t in range(n)]
# A packed (source key, target) is enough for incidence. Routes are recovered
# from the original records after selecting the cover.
packed = [(key << 10) | (i//width)
          for i, (key, _) in enumerate(struct.iter_unpack("<QH", raw))]
packed.sort()
by_mask = {}
degrees = Counter()
last_key, mask = -1, 0
def finish(key, bits):
    if key < 0:
        return
    degree = bits.bit_count()
    degrees[degree] += 1
    if degree > 1 and (bits not in by_mask or key < by_mask[bits]):
        by_mask[bits] = key
for v in packed:
    key, t = v >> 10, v & 1023
    if key != last_key:
        finish(last_key, mask)
        last_key, mask = key, 0
    mask |= 1 << t
finish(last_key, mask)
del packed
assert len(set(direct)) == n

# Include a singleton option for every target. Multi-target sources can only
# improve this cover, and identical incidence masks need one representative.
heap = [(-bits.bit_count(), key, bits) for bits, key in by_mask.items()]
heap.extend((-1, key, 1 << t) for t, key in enumerate(direct))
heapq.heapify(heap)
remaining = (1 << n)-1
selected = {}
while remaining:
    neg, key, bits = heapq.heappop(heap)
    gain = (bits & remaining).bit_count()
    if not gain:
        continue
    if gain != -neg:
        heapq.heappush(heap, (-gain, key, bits))
        continue
    selected[key] = bits & remaining
    remaining &= ~bits

# Integer dual weights: every source mask has total weight at most SCALE.
# Greedily raise individual target weights in order of least choice.
all_masks = list(by_mask) + [1 << t for t in range(n)]
inc = [[] for _ in range(n)]
for j, bits in enumerate(all_masks):
    while bits:
        low = bits & -bits
        inc[low.bit_length()-1].append(j)
        bits -= low
scale = 1_000_000
base = scale // max(degrees)
weights = [base] * n
slack = [scale - base*bits.bit_count() for bits in all_masks]
for t in sorted(range(n), key=lambda t: (len(inc[t]), t)):
    w = min(slack[j] for j in inc[t])
    weights[t] += w
    for j in inc[t]:
        slack[j] -= w
assert min(slack) >= 0
lower = (sum(weights)+scale-1)//scale
(root/"fiber-three-move-dual.json").write_text(json.dumps(dict(scale=scale, weights=weights))+"\n")

parent = list(range(n))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
for bits in by_mask:
    first = (bits & -bits).bit_length()-1
    bits &= bits-1
    while bits:
        low = bits & -bits
        a, b = find(first), find(low.bit_length()-1)
        parent[a] = b
        bits -= low
component_sizes = Counter(find(t) for t in range(n))

assign = {}
for key, bits in selected.items():
    while bits:
        low = bits & -bits
        assign[low.bit_length()-1] = key
        bits -= low
assert len(assign) == n
best = {}
for i, (key, gi) in enumerate(struct.iter_unpack("<QH", raw)):
    t, wi = divmod(i, width)
    if assign[t] != key:
        continue
    candidate = len(words[wi]), wi, gi
    if t not in best or candidate < best[t]:
        best[t] = candidate
assert len(best) == n
source_cost = {}
for t, (cost, _, _) in best.items():
    key = assign[t]
    source_cost[key] = max(source_cost.get(key, 0), cost)
with (root/"fiber-three-move-cover.tsv").open("w") as f:
    for t in range(n):
        _, wi, gi = best[t]
        f.write(f"{t}\t{assign[t]}\t{wi}\t{gi}\n")
out = dict(scope="Center-pair projection only. Source fibers require independent "
                 "full-state proofs at 23 minus their maximum assigned tail cost.",
           targets=n, projected_words=width, routes=n*width,
           source_orbits=sum(degrees.values()), source_target_degree_histogram=dict(degrees),
           distinct_multi_target_masks=len(by_mask), maximum_source_gain=max(degrees),
           component_size_histogram=dict(Counter(component_sizes.values())),
           feasible_greedy_sources=len(source_cost), dual_lower_bound=lower,
           dual_scale=scale, dual_weight_sum=sum(weights),
           source_required_budget_histogram=dict(Counter(23-c for c in source_cost.values())),
           assigned_tail_cost_histogram=dict(Counter(c for c, _, _ in best.values())),
           seconds=time.monotonic()-started)
(root/"fiber-three-move-cover.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
