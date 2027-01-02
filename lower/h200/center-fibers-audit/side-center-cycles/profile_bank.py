"""Test the compiled pure-center bank after at most two goal moves.

This is an exact union for the exhibited words with additive cost, not an
unrestricted search. It is limited to the 24 literal named representatives.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, group_actions, identity, moves, play
from compile_cycles import SIDE, OTHER, ID, inverse

SIDE_OFF = tuple(i - 36 for i in SIDE)


def anchor_bounds(bank, zs):
    # From a fixed full-state anchor u,w, a bank word can reach target z on
    # side 0 only if u = z[inverse(p0)]. Group by u and count distinct p1.
    # This upper bounds distinct target w even if some colorings coincide.
    actions = [(tuple(range(12)), ID, 0)]
    for row in bank:
        p = bytes.fromhex(row['centers'])
        p0 = bytes(SIDE.index(p[i - 36]) for i in SIDE)
        p1 = bytes(OTHER.index(p[i - 36]) for i in OTHER)
        actions.append((p0, p1, len(row['word'])))
    rows = []
    for i, z in enumerate(zs):
        bounds = {}
        for cap in (21, 22, 23):
            groups = defaultdict(set)
            for p0, p1, cost in actions:
                if cost <= cap:
                    u = bytes(z[j] for j in inverse(bytes(p0)))
                    groups[u].add(p1)
            mx = max(map(len, groups.values()))
            n = (369600 + mx - 1) // mx
            # Only one full state is removed in slice 12. All other
            # corner/edge fibers still require all 369,600 colors.
            total = 2759049216000 * n
            if i == 12:
                total = (2759049216000 - 1) * n + (369599 + mx - 1) // mx
            bounds[cap] = dict(max_actions_per_source_palette=mx,
                               anchors_per_corner_edge_fiber_lower=n,
                               anchors_per_named_slice_lower=total)
        rows.append(dict(slice=i, bounds=bounds))
    return rows


def main():
    bank = json.loads((HERE / 'result.json').read_text())['pure_center_bank']
    manifest = json.loads((H / 'results/global-checker-guard-selected-slices.json').read_text())
    zs = [bytes.fromhex(o['representative']) for r in manifest['rows'] for o in r['color_orbits']]
    index = {z: i for i, z in enumerate(zs)}
    assert len(index) == 24
    # Keep shortest exhibited goal-to-base path for each physical state.
    bases = {}
    for i, frame in enumerate(frames):
        for w in [()] + [(a,) for a in range(16)] + [(a, b) for a in range(16) for b in range(16)]:
            x = play(frame, w)
            if x not in bases or len(w) < len(bases[x][1]):
                bases[x] = i, w
    hits = [{} for _ in zs]
    for x, (frame, w) in bases.items():
        for row in bank:
            v = tuple(int(c, 16) for c in row['word'])
            if len(w) + len(v) > 23:
                continue
            perm = bytes.fromhex(row['centers'])
            assert len(perm) == 24 and set(perm) == set(range(36, 60))
            centers = bytes(x[j] for j in perm)
            z = bytes(centers[j] for j in SIDE_OFF)
            if z not in index:
                continue
            y = x[:36] + centers
            word = w + v
            assert play(frames[frame], word) == y
            h = hits[index[z]]
            if y not in h or (len(word), frame, word) < (len(h[y][1]), h[y][0], h[y][1]):
                h[y] = frame, word
    rows = []
    for i, h in enumerate(hits):
        hist = Counter(len(w) for _, w in h.values())
        example = None
        if h:
            x = min(h)
            f, w = h[x]
            example = dict(state=x.hex(), goal_frame=f, word=''.join(format(m, 'x') for m in w))
        rows.append(dict(slice=i, distinct_states=len(h),
                         exhibited_cost_histogram=dict(sorted(hist.items())), example=example))
    b = bytes.fromhex((HERE.parent / 'boundary-b/cases/B03.tsv').read_text().split()[1])
    images = {bytes(c[b[p[i]]] for i in range(60)) for p, c in group_actions()}
    matches = [x for x in images if bytes(x[i] for i in SIDE) == zs[12]]
    assert len(matches) == 1
    print(json.dumps(dict(scope='Exhibited pure-center bank after <=2 moves from a goal; additive cost <=23. Literal named side 0 only.',
                          distinct_goal_bases=len(bases), bank_size=len(bank), rows=rows,
                          free_anchor_capacity_bounds=anchor_bounds(bank, zs),
                          b03_in_union=matches[0] in hits[12]), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
