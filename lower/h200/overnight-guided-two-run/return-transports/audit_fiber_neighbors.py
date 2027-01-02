"""Independently replay and canonicalize all one-move center-pair neighbors.

This is a projection audit. No full-state solve or edge search is performed.
"""
from collections import Counter
from pathlib import Path
import json, os, struct, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import solved, moves, step, group_actions
from global_checker_guard_slice_seeds import S, transform

started = time.monotonic()
colors = ((39, 40, 42, 43), (36, 37, 38, 41))
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
palettes = [[bytes(cs[(v >> (2*i)) & 3] for i in range(12)) for v in codes]
            for cs in colors]
ranks = [{p: i for i, p in enumerate(rows)} for rows in palettes]
targets = list(struct.iter_unpack("<II", (root/"fiber-targets.bin").read_bytes()))
neighbors = list(struct.iter_unpack("<QH", (root/"fiber-neighbors.bin").read_bytes()))
group = group_actions()
assert len(targets) == 864 and len(neighbors) == 864*16 and len(group) == 576

# Independently derive the action from the 60-site permutations. Translation
# uses physical color labels, rather than the native two-bit lookup tables.
actions = []
for p, c in group:
    sides = []
    for dst in range(2):
        src = next(s for s in range(2) if p[S[dst][0]] in S[s])
        perm = tuple(S[src].index(p[j]) for j in S[dst])
        sides.append((src, perm, c))
    actions.append(sides)

def mapped(rows, action):
    return tuple(bytes(c[rows[src][i]] for i in perm) for src, perm, c in action)

keys = set()
checked = 0
for ti, (a, b) in enumerate(targets):
    state = bytearray(solved)
    for side, rank in enumerate((a, b)):
        for j, color in zip(S[side], palettes[side][rank]):
            state[j] = color
    for mi, move in enumerate(moves):
        key, gi = neighbors[ti*16+mi]
        moved = step(bytes(state), move)
        actual = transform(moved, *group[gi])
        pair = tuple(ranks[s][bytes(actual[j] for j in S[s])] for s in range(2))
        assert (pair[0] << 19 | pair[1]) == key
        rows = tuple(bytes(moved[j] for j in S[s]) for s in range(2))
        # Full minimization verifies that distinct native keys really denote
        # distinct orbits, beyond checking their recorded action.
        for action in actions:
            image = mapped(rows, action)
            k = ranks[0][image[0]] << 19 | ranks[1][image[1]]
            assert k >= key
        keys.add(key)
        checked += 1

out = dict(scope="One-move center-pair projection only. A source fiber fixes all "
                 "24 centers and leaves edges/corners unrestricted. No source "
                 "fiber is proved solvable by this audit.",
           targets=len(targets), moves=len(moves), symmetries=len(group),
           physical_action_replays=checked, full_orbit_minimizations=checked,
           distinct_neighbor_orbits=len(keys),
           neighbor_orbit_multiplicities=dict(Counter(Counter(k for k, _ in neighbors).values())),
           minimum_distinct_source_fibers_for_these_targets=len(targets) if len(keys)==checked else None,
           source_cost_required=22, target_cost_if_sources_proved=23,
           seconds=time.monotonic()-started)
(root/"fiber-neighbor-audit.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
