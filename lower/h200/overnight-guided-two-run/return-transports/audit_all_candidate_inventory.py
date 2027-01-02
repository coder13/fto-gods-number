"""Reconcile existing archives against every two-turn candidate source fiber."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import gzip
import json
import os
import struct
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
review = Path(os.environ.get("FTO_REVIEW", project.parents[1] / "docs/review"))
sys.path.insert(0, str(project))
from model import solved, step, group_actions
from global_checker_guard_slice_seeds import S, transform
from global_checker_route import A, End
from extend23 import check

started = time.monotonic()
codes = struct.unpack("<369600I", (root / "center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
digits = [{c: i for i, c in enumerate(cs)} for cs in ((39, 40, 42, 43), (36, 37, 38, 41))]
colors = ((39, 40, 42, 43), (36, 37, 38, 41))

@lru_cache(None)
def center_rank(a, b):
    return (rank[sum(digits[0][c] << (2*i) for i, c in enumerate(a))] << 19) | \
           rank[sum(digits[1][c] << (2*i) for i, c in enumerate(b))]

def key(x):
    return center_rank(bytes(x[j] for j in S[0]), bytes(x[j] for j in S[1]))

manifest = json.loads((review / "panel/manifest.json").read_text())
bodies = {f'{r["slice"]}/{r["sample"]}': bytes.fromhex(r["body"]) for r in manifest["bodies"]}
corners = sorted(step(solved, p)[:24] for p in End(A).core)
assert len(corners) == len(set(corners)) == 11520
explicit = {
    "guard_slice": ("global-checker-guard-slice-witnesses.tsv.gz", 1, 2),
    "frontier_returns": ("global-frontier-returns.tsv.gz", 0, 1),
    "reverse3": ("global-reverse3/solutions.tsv.gz", 0, 1),
    "region_inside": ("global-checker-target-ownership-v1/region-neighbors/inside-solutions.tsv.gz", 1, 2),
    "region_outside": ("global-checker-target-ownership-v1/region-neighbors/outside-solutions.tsv.gz", 1, 2),
    "splice_union": ("global-checker-target-ownership-v1/body6576-splice-union/witnesses.tsv.gz", 1, 2),
}

def records():
    with gzip.open(review / "panel/witnesses.tsv.gz", "rt") as f:
        for line in f:
            label, corner, word = line.split()
            yield "panel", corners[int(corner)] + bodies[label], word
    for label, (path, si, wi) in explicit.items():
        with gzip.open(project / "results" / path, "rt") as f:
            for line in f:
                fields = line.split()
                yield label, bytes.fromhex(fields[si]), fields[wi]

body = bytes.fromhex((root.parent / "batch-edge/body.hex").read_text().strip())
base = bytes(24) + body
fixed_rank = key(base) >> 19
queries = {(fixed_rank << 19) | q for q in range(369600)}
scanned = Counter()
for label, x, word in records():
    assert len(x) == 60
    queries.add(key(x))
    scanned[label] += 1
with tempfile.TemporaryDirectory() as tmp:
    src, dst = Path(tmp)/"keys", Path(tmp)/"matches"
    with src.open("wb") as f:
        for k in sorted(queries):
            f.write(struct.pack("<Q", k))
    run = subprocess.run([str(root/"fiber_key_normalize"), str(root/"center-codes.bin"),
        str(root/"fiber-actions.bin"), str(root/"fiber-neighbors-two.bin"), str(src), str(dst)],
        check=True, capture_output=True, text=True, timeout=120)
    norm_report = json.loads(run.stdout)
    maps = defaultdict(list)
    for raw, canonical, action in struct.iter_unpack("<QQH", dst.read_bytes()):
        maps[raw].append((canonical, action))
group = group_actions()
for raw, actions in maps.items():
    assert len({k for k, _ in actions}) == 1
    x = bytearray(base)
    for side, r in enumerate((raw >> 19, raw & ((1 << 19)-1))):
        for i, j in enumerate(S[side]):
            x[j] = colors[side][(codes[r] >> (2*i)) & 3]
    assert all(key(transform(bytes(x), *group[g])) == k for k, g in actions)

credits = defaultdict(dict)
hits = Counter()
def add(label, x, cost):
    raw = key(x)
    actions = maps[raw]
    canonical = actions[0][0]
    state = min(transform(x, *group[g]) for _, g in actions)
    assert key(state) == canonical
    credits[canonical][state] = min(cost, credits[canonical].get(state, 24))
    hits[label] += 1

for label, x, word in records():
    if key(x) not in maps or len(word) > 23:
        continue
    sol = [int(c, 16) for c in word]
    check(x, sol, 23)
    add(label, x, len(sol))

packed_rows = {raw & ((1 << 19)-1): raw for raw in maps if raw >> 19 == fixed_rank}
assert len(packed_rows) < 10000
with gzip.open(root / "source-union8.ledger.gz", "rb") as f:
    for q in range(369600):
        row = f.read(2880)
        assert len(row) == 2880
        if q not in packed_rows:
            continue
        raw = packed_rows[q]
        for ci, corner in enumerate(corners):
            tier = (row[ci >> 2] >> (2*(ci & 3))) & 3
            if not tier:
                continue
            x = bytearray(base)
            x[:24] = corner
            for i, j in enumerate(S[1]):
                x[j] = colors[1][(codes[q] >> (2*i)) & 3]
            assert key(x) == raw
            add("packed_union8", bytes(x), 24-tier)
    assert not f.read(1)

with (root / "uniform-all-candidate-credits.tsv").open("w") as f:
    for k, states in sorted(credits.items()):
        hist = Counter(states.values())
        f.write(f"{k}\t{hist[21]+sum(n for c,n in hist.items() if c<21)}\t"
                f"{sum(n for c,n in hist.items() if c<=22)}\t{len(states)}\n")
out = dict(scope="Existing explicit and packed inventories intersected with all "
                "193,686 candidate source fibers. Explicit matches dual-replayed. "
                "Packed credits depend on the audited ledger construction.",
           scanned=dict(scanned), normalization=norm_report, packed_rows=len(packed_rows),
           raw_hits=dict(hits), source_fibers_with_credits=len(credits),
           distinct_orbits=sum(map(len, credits.values())),
           seconds=time.monotonic()-started)
(root / "uniform-all-candidate-inventory.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
