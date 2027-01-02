"""Apply the depth-20 word bound to every three-move source candidate."""
from collections import Counter
from pathlib import Path
import heapq, json, struct, time

root = Path(__file__).resolve().parent
started = time.monotonic()
old = json.loads((root/"center-word-bound.json").read_text())
log = [json.loads(line) for line in (root/"center-word-fiber-fast-run.log").read_text().splitlines()
       if line.startswith("{")]
completed = next(r for r in reversed(log) if r.get("stage") == "complete")
expected = int(old["all_palettes"][20]["total_words"])-int(old["all_palettes"][19]["total_words"])
assert int(completed["weighted_spherical_words"]) == expected
assert next(r for r in log if r.get("stage") == "indexed")["orbits"] == 237227020
assert next(r for r in log if r.get("stage") == "bfs")["radius"] == 12
raw = (root/"center-word-all-source-counts.bin").read_bytes()
counts = dict(struct.iter_unpack("<QQ", raw))
assert len(counts) == 2456342
population = 239500800*11520
words = json.loads((root/"fiber-words-three.json").read_text())
routes = (root/"fiber-neighbors-three.bin").read_bytes()
assert len(words) == 2913 and len(routes) == 864*len(words)*10

# A three-turn route needs its source within 20. Shorter routes cannot be
# vetoed by a depth-20 count and remain in the optimistic candidate set.
packed = []
rejected = 0
for i, (key, _) in enumerate(struct.iter_unpack("<QH", routes)):
    t, wi = divmod(i, len(words))
    if len(words[wi]) == 3 and counts[key] < population:
        rejected += 1
    else:
        packed.append((key << 10) | t)
packed.sort()
masks = {}
source_degrees = Counter()
last, bits = -1, 0
def finish(key, mask):
    if key < 0:
        return
    size = mask.bit_count()
    source_degrees[size] += 1
    if size > 1 and (mask not in masks or key < masks[mask]):
        masks[mask] = key
for v in packed:
    key, t = v >> 10, v & 1023
    if key != last:
        finish(last, bits)
        last, bits = key, 0
    bits |= 1 << t
finish(last, bits)
del packed
direct = [struct.unpack_from("<QH", routes, 10*t*len(words))[0] for t in range(864)]
assert len(set(direct)) == 864
heap = [(-m.bit_count(), k, m) for m, k in masks.items()]
heap.extend((-1, k, 1 << t) for t, k in enumerate(direct))
heapq.heapify(heap)
left, selected = (1 << 864)-1, []
while left:
    neg, key, mask = heapq.heappop(heap)
    gain = (mask & left).bit_count()
    if not gain:
        continue
    if gain != -neg:
        heapq.heappush(heap, (-gain, key, mask))
        continue
    selected.append(key)
    left &= ~mask

selected_reports = []
for name in ("two", "three"):
    ws = json.loads((root/("fiber-words-"+name+".json")).read_text())
    budgets = {}
    for line in (root/("fiber-"+name+"-move-cover.tsv")).read_text().splitlines():
        _, key, wi, _ = map(int, line.split())
        budgets[key] = min(budgets.get(key, 23), 23-len(ws[wi]))
    need20 = [k for k, b in budgets.items() if b <= 20]
    veto = [k for k in need20 if counts[k] < population]
    selected_reports.append(dict(rule=name, sources=len(budgets), need20=len(need20),
        vetoed_need20=len(veto), vetoed_keys=sorted(veto)))
values = sorted(counts.values())
out = dict(scope="Exact normal-form word upper bounds for fixed center-pair "
                 "fibers through depth 20. Shorter-tail candidates are retained "
                 "optimistically; a surviving candidate is not a full-state proof.",
           fiber_population=population, quotient_states=237227020,
           weighted_spherical_words_checked=str(expected), source_candidates=len(counts),
           source_count20_below_population=sum(v < population for v in values),
           min_words20=values[0], median_words20=values[len(values)//2], max_words20=values[-1],
           three_turn_routes_rejected=rejected, optimistic_source_degree_histogram=dict(source_degrees),
           optimistic_max_source_gain=max(source_degrees),
           optimistic_greedy_source_count=len(set(selected)), selected=selected_reports,
           seconds=time.monotonic()-started)
(root/"center-word-all-sources-verified.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps({**out, "selected": [{k:v for k,v in r.items() if k != "vetoed_keys"}
                                      for r in selected_reports]}), flush=True)
