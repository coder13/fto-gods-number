"""Intersect existing witness inventories with the weighted source fibers.

No new search is performed. The packed ledger is credited conditionally on its
existing construction, while matching explicit words are replayed in both models.
"""
from collections import Counter
from pathlib import Path
from random import Random
import gzip
import json
import os
import struct
import sys
import time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import solved, group_actions, step
from global_checker_guard_slice_seeds import S, transform, inv
from global_checker_route import A, End
from extend23 import check

started = time.monotonic()
review = Path(os.environ.get("FTO_REVIEW", project.parents[1] / "docs/review"))
codes = struct.unpack("<369600I", (root / "center-codes.bin").read_bytes())
rank = {code: i for i, code in enumerate(codes)}
colors = ((39, 40, 42, 43), (36, 37, 38, 41))
digits = [{c: i for i, c in enumerate(side)} for side in colors]
sites = tuple(S[0]) + tuple(S[1])
rows = [tuple(map(int, l.split())) for l in
        (root / "uniform-fiber-weighted-routes.tsv").read_text().splitlines()]
budgets = {}
for _, key, _, _, budget in rows:
    budgets[key] = min(budgets.get(key, 23), budget)
assert len(budgets) == 616
group = group_actions()
inverses = [(inv(p), inv(c)) for p, c in group]
images = {}
for key in budgets:
    values = {}
    for side, r in enumerate((key >> 19, key & ((1 << 19)-1))):
        values.update({j: colors[side][(codes[r] >> (2*i)) & 3] for i, j in enumerate(S[side])})
    for gi, (p, c) in enumerate(group):
        image = bytes(c[values[p[j]]] for j in sites)
        if image not in images:
            images[image] = (key, [])
        old, actions = images[image]
        assert old == key
        actions.append(gi)


def center_key(x):
    return bytes(x[j] for j in sites)


def canonical(x, image):
    key, actions = images[image]
    return key, min(transform(x, *inverses[g]) for g in actions)


credits = {}
by_source = {}
def credit(x, image, cost, source):
    key, state = canonical(x, image)
    if cost > budgets[key]:
        return
    if state not in credits or cost < credits[state]:
        credits[state] = cost
    by_source.setdefault(source, set()).add(state)


corners = sorted(step(solved, p)[:24] for p in End(A).core)
assert len(corners) == len(set(corners)) == 11520
manifest = json.loads((review / "panel/manifest.json").read_text())
panel_bodies = {f'{r["slice"]}/{r["sample"]}': bytes.fromhex(r["body"])
                for r in manifest["bodies"]}
panel_images = {label: center_key(bytes(24)+body) for label, body in panel_bodies.items()}
panel_rows = replayed = 0
with gzip.open(review / "panel/witnesses.tsv.gz", "rt") as f:
    for line in f:
        label, corner, word = line.split()
        image = panel_images[label]
        panel_rows += 1
        if image in images and len(word) <= budgets[images[image][0]]:
            x = corners[int(corner)] + panel_bodies[label]
            sol = [int(c, 16) for c in word]
            check(x, sol, 23)
            replayed += 1
            credit(x, image, len(sol), "explicit_panel")

# These inventories contain full states and explicit words. Their formats
# differ only in the columns holding those two fields.
explicit_files = {
    "guard_slice": ("global-checker-guard-slice-witnesses.tsv.gz", 1, 2),
    "frontier_returns": ("global-frontier-returns.tsv.gz", 0, 1),
    "reverse3": ("global-reverse3/solutions.tsv.gz", 0, 1),
    "region_inside": ("global-checker-target-ownership-v1/region-neighbors/inside-solutions.tsv.gz", 1, 2),
    "region_outside": ("global-checker-target-ownership-v1/region-neighbors/outside-solutions.tsv.gz", 1, 2),
    "splice_union": ("global-checker-target-ownership-v1/body6576-splice-union/witnesses.tsv.gz", 1, 2),
}
explicit_stats = {}
for label, (path, state_col, word_col) in explicit_files.items():
    scanned = verified = 0
    with gzip.open(project / "results" / path, "rt") as f:
        for line in f:
            fields = line.split()
            x = bytes.fromhex(fields[state_col])
            assert len(x) == 60
            image, word = center_key(x), fields[word_col]
            scanned += 1
            if image in images and len(word) <= budgets[images[image][0]]:
                sol = [int(c, 16) for c in word]
                check(x, sol, 23)
                credit(x, image, len(sol), label)
                verified += 1
    explicit_stats[label] = dict(scanned=scanned, dual_replayed=verified)

# The packed source ledger fixes the first side and edge permutation. Only
# rows whose center image belongs to one of the source fibers need decoding.
body = bytes.fromhex((root.parent / "batch-edge/body.hex").read_text().strip())
base = bytearray(solved)
base[24:] = body
fixed = bytes(base[j] for j in S[0])
fixed_rows = {}
for image in images:
    if image[:12] != fixed:
        continue
    code = sum(digits[1][c] << (2*i) for i, c in enumerate(image[12:]))
    fixed_rows[rank[code]] = image
ledger_rows = ledger_cells = 0
packed_queries = bytearray()
sample_rng = Random(20270102)
sample_seen = Counter()
samples = {}
if fixed_rows:
    with gzip.open(root / "source-union8.ledger.gz", "rb") as f:
        row_bytes = len(corners)//4
        for r in range(369600):
            row = f.read(row_bytes)
            assert len(row) == row_bytes
            if r not in fixed_rows:
                continue
            ledger_rows += 1
            image = fixed_rows[r]
            for ci, corner in enumerate(corners):
                tier = (row[ci >> 2] >> (2*(ci & 3))) & 3
                if not tier:
                    continue
                cost = 24-tier
                if cost > budgets[images[image][0]]:
                    continue
                x = bytearray(base)
                x[:24] = corner
                for j, c in zip(S[1], image[12:]):
                    x[j] = c
                x = bytes(x)
                assert center_key(x) == image
                packed_queries.extend(struct.pack("<IB", r*11520+ci, tier))
                sample_seen[cost] += 1
                bucket = samples.setdefault(cost, [])
                record = dict(state=x.hex(), cost=cost)
                if len(bucket) < 12:
                    bucket.append(record)
                else:
                    n = sample_rng.randrange(sample_seen[cost])
                    if n < 12:
                        bucket[n] = record
                credit(x, image, cost, "packed_union8")
                ledger_cells += 1
        assert not f.read(1)

credited_by_budget = Counter(budgets[images[center_key(x)][0]] for x in credits)
out = dict(scope="Existing inventories intersected with the 616 weighted source fibers. "
                 "No new search. Explicit panel matches dual-replayed. Packed-ledger credits "
                 "depend on its previously audited construction.",
           source_fibers=len(budgets), total_project_orbit_obligations=1655429543165952,
           panel_rows=panel_rows, panel_replayed=replayed,
           explicit_files=explicit_stats,
           packed_center_rows=ledger_rows, packed_eligible_cells=ledger_cells,
           project_orbits_by_source={k: len(v) for k, v in by_source.items()},
           distinct_credited_orbits=len(credits), credited_cost_histogram=dict(Counter(credits.values())),
           credited_by_required_budget=dict(sorted(credited_by_budget.items())),
           remaining_obligations=1655429543165952-len(credits), seconds=time.monotonic()-started)
(root / "uniform-source-inventory.json").write_text(json.dumps(out, indent=2) + "\n")
(root / "uniform-source-inventory-samples.json").write_text(json.dumps(
    [r for cost in sorted(samples) for r in samples[cost]], indent=2) + "\n")
(root / "uniform-source-queries.bin").write_bytes(packed_queries)
print(json.dumps(out), flush=True)
