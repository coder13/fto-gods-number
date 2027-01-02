"""Check transported-baseline overlap by physical inverse routes.

The positive controls are independently replayed ordinary one-move transports.
Only queried source bytes are retained while the compressed ledger is streamed.
"""
from pathlib import Path
from itertools import combinations
import gzip, json, os, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import solved, moves, step, group_actions
from global_checker_guard_slice_seeds import S
from global_checker_route import A, End

t = time.monotonic()
plan = json.loads((project / "results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
body = bytes.fromhex((root.parent / "batch-edge/body.hex").read_text())
digits = {c: i for i, c in enumerate((36, 37, 38, 41))}
def code(p):
    return sum(digits[c] << (2*i) for i, c in enumerate(p))
codes = []
for a in combinations(range(12), 3):
    rest = tuple(i for i in range(12) if i not in a)
    for b in combinations(rest, 3):
        rem = tuple(i for i in rest if i not in b)
        for c in combinations(rem, 3):
            codes.append(sum(1 << (2*i) for i in b) + sum(2 << (2*i) for i in c)
                         + sum(3 << (2*i) for i in rem if i not in c))
rank = {v: i for i, v in enumerate(sorted(codes))}
corners = sorted(step(solved, p)[:24] for p in End(A).core)
ci = {c: i for i, c in enumerate(corners)}
assert len(rank) == 369600 and len(ci) == 11520

def inverse(p):
    q = bytearray(60)
    for i, v in enumerate(p):
        q[v] = i
    return bytes(q)

# Invert the physical transformation and first move. Test the fixed edge
# directly before constructing a full state. No native route tables are read.
routes = []
for p, c in group_actions():
    if p[S[0][0]] not in S[1]:
        continue
    for m in moves:
        im = inverse(m)
        routes.append((bytes(p[im[j]] for j in range(24, 36)), c, p, im))

post = json.loads((root / "post-transport8-heldout.json").read_text())["rows"]
control = json.loads((root.parent / "transfer-depth7-audit/heldout.json").read_text())["rows"]
queries = []
for kind, rows in (("post", post), ("control", control)):
    for row in rows:
        y = bytes.fromhex(row["state"])
        found = set()
        for ep, col, pos, im in routes:
            if bytes(col[y[j]] for j in ep) != body[:12]:
                continue
            z = bytes(col[y[j]] for j in pos)
            x = step(z, im)
            if bytes(x[j] for j in S[0]) != named[0]:
                continue
            q = rank[code(bytes(x[j] for j in S[1]))]
            found.add(q*11520 + ci[x[:24]])
        if kind == "control":
            assert found, (kind, row["key"])
        queries.append((kind, row["tier"], found))

offsets = sorted({ix >> 2 for _, _, found in queries for ix in found})
values = {}
with gzip.open(root / "source-union8.ledger.gz", "rb") as f:
    for offset in offsets:
        f.seek(offset)
        b = f.read(1)
        assert b
        values[offset] = b[0]
stats = {}
for kind, tier, found in queries:
    best = max(((values[ix >> 2] >> (2*(ix & 3))) & 3 for ix in found), default=0)
    s = stats.setdefault(kind, dict(rows=0, baseline23=0, baseline22=0, at_claimed_tier=0))
    s["rows"] += 1
    s["baseline23"] += best >= 2
    s["baseline22"] += best >= 3
    s["at_claimed_tier"] += best >= (3 if tier == 2 else 2)
assert stats["post"]["baseline23"] == 0
assert stats["control"]["at_claimed_tier"] == stats["control"]["rows"]
out = dict(scope="Physical inverse-route sample check of baseline membership, with transported positive controls.",
           stats=stats, source_bytes_queried=len(offsets), seconds=time.monotonic()-t)
(root / "post-transport8-audit.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out), flush=True)
