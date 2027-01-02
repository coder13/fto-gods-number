"""Check packed-credit sample links against the independent cheap source ledger."""
from pathlib import Path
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
from model import identity, solved, step, play, undo, moves, group_actions
from global_checker_guard_slice_seeds import S, transform, inv
from global_checker_route import A, End
from extend23 import rename

started = time.monotonic()
codes = struct.unpack("<369600I", (root / "center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
corners = sorted(step(solved, p)[:24] for p in End(A).core)
corner_rank = {c: i for i, c in enumerate(corners)}
body = bytes.fromhex((root.parent / "batch-edge/body.hex").read_text().strip())
base = bytes(24) + body
fixed = bytes(base[j] for j in S[0])
digit = {c: i for i, c in enumerate((36, 37, 38, 41))}
group = group_actions()
by_color = {}
for p, c in group:
    by_color.setdefault(c, []).append(p)
probe = play(solved, (0, 1, 10, 4))
actions = []
for line in (root / "actions.tsv").read_text().splitlines():
    depth, _, word, rawp, rawc = line.split()
    depth = int(depth)
    if not depth:
        continue
    word = [int(c, 16) for c in word]
    p, c = bytes.fromhex(rawp), bytes.fromhex(rawc)
    assert len(word) == depth
    q = play(identity, word)
    matches = [g for g in by_color[c] if step(q, g) == p]
    assert len(matches) == 1
    g = matches[0]
    assert play(transform(play(probe, word), g, c), rename(g, undo(word))) == transform(probe, g, c)
    actions.append((depth, inv(p), inv(c)))
assert len(actions) == 1234  # The native union deduplicates equivalent actions.
samples = json.loads((root / "uniform-source-inventory-samples.json").read_text())
queries = []
for sample in samples:
    x, cost = bytes.fromhex(sample["state"]), sample["cost"]
    candidates = []
    for depth, ip, ic in actions:
        if depth + 17 > cost:
            continue
        z = transform(x, ip, ic)
        if z[24:36] != body[:12] or bytes(z[j] for j in S[0]) != fixed:
            continue
        code = sum(digit[z[j]] << (2*i) for i, j in enumerate(S[1]))
        ix = rank[code]*11520 + corner_rank[z[:24]]
        candidates.append((ix, depth))
    queries.append(candidates)
values = {}
with gzip.open(root / "cheap8.ledger.gz", "rb") as f:
    for offset in sorted({ix >> 2 for candidates in queries for ix, _ in candidates}):
        f.seek(offset)
        b = f.read(1)
        assert b
        values[offset] = b[0]
linked, rows = 0, []
for sample, candidates in zip(samples, queries):
    cost, found = sample["cost"], None
    for ix, depth in candidates:
        tier = (values[ix >> 2] >> (2*(ix & 3))) & 3
        if tier and 20-tier+depth <= cost:
            found = dict(source_tier=tier, tail=depth, bound=20-tier+depth)
            break
    linked += found is not None
    rows.append(dict(cost=cost, link=found))
out = dict(scope="Physical inverse links from deterministic packed-credit samples to "
                 "the separately audited cheap8 ledger. A missing link may be a direct "
                 "baseline credit. This does not replay the cheap8 solution words.",
           samples=len(samples), linked=linked, actions_checked=len(actions), rows=rows,
           seconds=time.monotonic()-started)
(root / "uniform-source-link-audit.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "rows"}), flush=True)
