"""Price the edge projection of alternating four- and five-run routes."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from model import play, rotations, solved, step

ED = tuple(range(24, 36))


def main():
    start = time.monotonic()
    manifest_path = HERE/'four-run-body-panel-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    report = json.loads((HERE/'four-run-body-panel.json').read_text())
    assert sha256(manifest_path.read_bytes()).hexdigest() == report['manifest_sha256']
    groups = [End(A), End(B)]
    trits, prices, paths = [], [], []
    for group in groups:
        assert all(proj(p, ED) == bytes(range(12)) for p in group.core)
        trits.append([proj(p, ED) for p in group.trit])
        best = [min(range(11520), key=lambda c: group.depth[81*c+t]) for t in range(81)]
        prices.append([group.depth[81*c+t] for t,c in enumerate(best)])
        paths.append([group.path(81*c+t) for t,c in enumerate(best)])
        assert len(set(trits[-1])) == 81

    def table(order):
        # For each projected permutation retain a cheapest tuple of trits.
        out = {bytes(range(12)): (0, ())}
        for side in order:
            nxt = {}
            for p, (cost, ids) in out.items():
                for t, q in enumerate(trits[side]):
                    r, d = mul(p, q), cost + prices[side][t]
                    if r not in nxt or d < nxt[r][0]: nxt[r] = d, ids + (t,)
            out = nxt
        return out

    tables = {order: table(order) for order in ((0,1),(1,0),(0,1,0),(1,0,1))}
    prefixes = {order: [(inv(p), cost, ids) for p, (cost, ids) in tables[order].items()]
                for order in ((0,1),(1,0))}
    def find(body, order):
        first, last = order[:2], order[2:]
        prefix, suffix = prefixes[first], tables[last]
        best = None
        for rr, rot in enumerate(rotations):
            y = step(bytes(24)+body, inv(rot))
            edge = bytes(v-24 for v in y[24:36])
            for pi, cost, ids in prefix:
                tail = suffix.get(mul(pi, edge))
                if tail is None: continue
                d = cost + tail[0]
                if best is None or d < best[0]: best = d, ids+tail[1], rr
        if best is None: return None
        d, ids, rr = best
        word = [m for side,t in zip(order,ids) for m in paths[side][t]]
        assert len(word) == d
        # A frame also moves edge labels. Compare to a solved physical state
        # with the requested edge row, rather than to the identity site labels.
        endpoint = step(play(solved, word), rotations[rr])
        assert endpoint[24:36] == body[:12]
        return dict(cost=d, trits=ids, frame=rr)

    # The four/five-run languages include every path of at most three
    # turns. Check their projected optimum against a direct multi-goal BFS.
    moves = __import__('model').moves
    edge_moves = [proj(p, ED) for p in moves]
    dist = {bytes(v-24 for v in f[24:36]): 0 for f in __import__('model').frames}
    frontier = set(dist)
    for d in range(1, 4):
        nxt = {mul(p, m) for p in frontier for m in edge_moves} - dist.keys()
        dist.update((p, d) for p in nxt)
        frontier = nxt
    rng = random.Random(415)
    controls = 0
    for d in range(4):
        layer = sorted(p for p, price in dist.items() if price == d)
        for edge in rng.sample(layer, min(3, len(layer))):
            body = bytes(v+24 for v in edge) + bytes(24)
            for orders in (((0,1,0,1),(1,0,1,0)), ((0,1,0,1,0),(1,0,1,0,1))):
                found = [find(body, order) for order in orders]
                assert min(x['cost'] for x in found if x is not None) == d
            controls += 1

    rows = []
    for row in manifest['bodies']:
        body = bytes.fromhex(row['body'])
        results = {}
        for n in (4, 5):
            orders = ((0,1,0,1),(1,0,1,0)) if n == 4 else ((0,1,0,1,0),(1,0,1,0,1))
            hits = [find(body, order) for order in orders]
            results[str(n)] = hits
        prev = next(r for r in report['rows'] if (r['slice'],r['sample']) == (row['slice'],row['sample']))
        if prev['covered23']: assert any(x is not None and x['cost'] <= 23 for x in results['4'])
        rows.append(dict(slice=row['slice'], sample=row['sample'], edges=results))
    summary = {}
    for n in ('4','5'):
        minima = [min((x['cost'] for x in r['edges'][n] if x is not None), default=None) for r in rows]
        summary[n] = dict(no_edge_match=sum(c is None for c in minima),
            feasible21=sum(c is not None and c <= 21 for c in minima),
            feasible23=sum(c is not None and c <= 23 for c in minima),
            minimum_cost_histogram=dict(Counter(str(c) for c in minima)))
    print(json.dumps(dict(manifest_sha256=sha256(manifest_path.read_bytes()).hexdigest(),
        shallow_bfs_states=len(dist), shallow_controls=controls,
        summary=summary, rows=rows, seconds=round(time.monotonic()-start,3),
        scope='Minimum edge-projection cost over both alternating run orders and '
              '12 frames. Other pieces are ignored, so feasibility is only a '
              'necessary condition for a full-state solution.'), indent=2))


if __name__ == '__main__':
    main()
