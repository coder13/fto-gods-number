"""Bound edge reach of a single move followed by edge-fixing corrections."""
from pathlib import Path
import json, os, struct, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, step, group_actions
from global_checker_guard_slice_seeds import S, inv

t = time.monotonic()
body = bytes(24) + bytes.fromhex((root.parent / "batch-edge/body.hex").read_text())
edges = set()
for p, c in group_actions():
    if p[S[1][0]] not in S[0]:
        continue
    hp, hc = inv(p), inv(c)
    for m in moves:
        z = step(body, m)
        edges.add(bytes(hc[z[hp[j]]] for j in range(24, 36)))
assert len(edges) == 16 * 288 == 4608

# The packed routes are a separate implementation of the same construction.
routes = (root.parent / "transfer-union/routes.bin").read_bytes()
raw = (root.parent / "transfer-union/edges.bin").read_bytes()
by_slice = [set() for _ in range(24)]
for q, s, e, r, a in struct.iter_unpack("<5I", routes):
    by_slice[s].add(raw[12*e:12*(e+1)])
assert all(v == edges for v in by_slice)
total_edges = 239500800
fiber = 11520 * 369600
out = dict(scope="Fixed source edge, any opposite palette and corner, one physical move, "
           "side-swapping normalization, then any correction fixing the edge and named palette. "
           "This bounds edge reach only in the named target frames.",
           targets=24, reachable_edges_per_target=len(edges), total_edges_per_target=total_edges,
           maximum_states_per_target=len(edges)*fiber,
           total_states_per_target=total_edges*fiber,
           maximum_fraction=len(edges)/total_edges,
           minimum_source_edges_per_target=(total_edges+len(edges)-1)//len(edges),
           seconds=time.monotonic()-t)
(root / "transport-edge-capacity.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out), flush=True)
