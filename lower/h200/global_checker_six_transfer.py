"""Transfer the frozen diagonal <=21 family to named slices, charging <=2 turns.

One route per (literal slice, edge) is retained. Different buckets are
disjoint; within a bucket only one injective image of the source is counted.
This does not search for all possible transfers or claim historical novelty.
"""
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path
from time import monotonic

from extend23 import check, rename
from global_checker_guard_slice_seeds import S, inv, transform
from global_checker_route import A, B, End
from model import frames, group_actions, identity, moves, play, solved, step, undo

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'results'


def main():
    start = monotonic()
    plan = json.loads((DATA / 'global-checker-guard-selected-slices.json').read_text())
    reps = [bytes.fromhex(o['representative']) for row in plan['rows']
            for o in row['color_orbits']]
    assert all(row['side'] == 0 for row in plan['rows'])
    src = json.loads((DATA / 'global-checker-shared-six-8x32.json').read_text())
    diag = json.loads((DATA / 'global-checker-six-diagonal.json').read_text())
    colors = sorted({solved[i] for i in S[0]})
    source_r = bytes(colors[i] for i in bytes.fromhex(src['fixed_palette']))
    source_edge = bytes.fromhex(src['edge'])
    source_slice = reps.index(source_r)
    assert source_slice == 12
    group = [(p, c) for p, c in group_actions() if {p[i] for i in S[0]} == set(S[0])]
    assert len(group) == 288
    # Each paired symmetry sends the goal to a goal and conjugates all moves.
    for p, c in group:
        assert transform(solved, p, c) in frames
        pi = inv(p)
        for m, cm in enumerate(rename(p, list(range(16)))):
            assert step(pi, step(moves[m], p)) == moves[cm]
    # Map each transformed named palette back to its literal representative.
    canonical = {}
    for sid, r in enumerate(reps):
        base = bytearray(solved)
        for i, v in zip(S[0], r):
            base[i] = v
        for gi, (p, c) in enumerate(group):
            variant = bytes(c[base[p[i]]] for i in S[0])
            if variant in canonical:
                assert canonical[variant][0] == sid, 'named palette orbits intersect'
            else:
                canonical[variant] = sid, gi
    inverse = [(inv(p), inv(c)) for p, c in group]
    # The source projection suffices for computing target bucket keys.
    base = bytearray(solved)
    for i, v in zip(S[0], source_r):
        base[i] = v
    base[24:36] = source_edge
    words = [((), identity)]
    words += [((m,), moves[m]) for m in range(16)]
    words += [((m, n), step(moves[m], moves[n])) for m in range(16)
              for n in range(16) if m % 8 != n % 8]
    best = {}
    hits = Counter()
    for pre, (p, c) in enumerate(group):
        r = bytes(c[base[p[i]]] for i in S[0])
        e = bytes(c[base[p[i]]] for i in range(24, 36))
        ri = dict(zip(S[0], r))
        ei = dict(zip(range(24, 36), e))
        for word, u in words:
            ru = bytes(ri[u[i]] for i in S[0])
            hit = canonical.get(ru)
            if hit is None:
                continue
            sid, post_forward = hit
            pu, cu = inverse[post_forward]
            eu = bytes(ei[u[i]] for i in range(24, 36))
            target_edge = bytes(cu[eu[pu[i] - 24]] for i in range(24, 36))
            bucket = sid, target_edge
            hits[len(word)] += 1
            route = (len(word), pre, word, post_forward)
            if bucket not in best or route < best[bucket]:
                best[bucket] = route
    source_bucket = source_slice, source_edge
    assert source_bucket in best and best[source_bucket][0] == 0
    best.pop(source_bucket)
    # Replay a bounded independent sample of actual <=21 source endpoints.
    # Use a fixed physical endpoint, then test distinct transfer routes.
    a, b = End(A), End(B)
    samples = []
    with gzip.open(DATA / (diag['source'] + '.tsv.gz'), 'rb') as f:
        digest = hashlib.sha256()
        for line in f:
            digest.update(line)
            qi, ci, d, ti, *cs = map(int, line.split())
            if d <= 21 and len(samples) < 4:
                samples.append((ti, cs, d))
    assert digest.hexdigest() == diag['source_sha256'] and len(samples) == 4
    routes = []
    for (sid, e), (cost, pre, ext, post) in sorted(best.items()):
        routes.append(dict(slice=sid, edge=e.hex(), cost=cost, pre=pre,
                           extension=list(ext), inverse_post_of=post))
    # Spread controls across prices and slices, with all if the set is small.
    selected = sorted(best.items(), key=lambda z: (z[1][0], z[0]))
    if len(selected) > 32:
        selected = [selected[i * (len(selected) - 1) // 31] for i in range(32)]
    for ti, cs, price in samples:
        word = []
        for j, (core, trit) in enumerate(zip(cs, src['tuples'][ti])):
            word += (a, b)[j % 2].path(81 * core + trit)
        x = play(solved, word)
        assert len(word) == price <= 21 and x[24:36] == source_edge
        assert bytes(x[i] for i in S[0]) == source_r
        check(x, undo(word), 21)
        for (sid, e), (cost, pre, ext, post) in selected:
            p, c = group[pre]
            pi, ci = inverse[post]
            y = transform(play(transform(x, p, c), ext), pi, ci)
            sol = rename(pi, undo(ext) + rename(p, undo(word)))
            assert len(sol) <= 21 + cost and y[24:36] == e
            assert bytes(y[i] for i in S[0]) == reps[sid]
            check(y, sol, 23)
    base21 = diag['budgets']['21']['states']
    base23 = diag['budgets']['23']['states']
    by_slice = Counter(s for s, e in best)
    by_price = Counter(v[0] for v in best.values())
    result = dict(source_slice=source_slice, source_edge=source_edge.hex(),
        source21=base21, source23=base23, named_slice_count=len(reps),
        side_preserving_symmetries=len(group), palette_variants=len(canonical),
        extension_words=len(words), matching_routes_by_cost=dict(sorted(hits.items())),
        new_buckets=len(best), buckets_by_min_extension=dict(sorted(by_price.items())),
        buckets_by_slice={str(i): by_slice[i] for i in range(len(reps))},
        transferred_states=len(best)*base21, union_with_source23=base23+len(best)*base21,
        replayed_source_words=len(samples), replayed_transfers=len(samples)*len(selected),
        seconds=round(monotonic()-start, 3),
        scope='One image per distinct literal named-slice/edge bucket; native conditional '
              'source count. Exact selected image union, not exhaustive routes or historical novelty.',
        routes=routes)
    path = DATA / 'global-checker-six-transfer.json'
    path.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'routes'}, indent=2))


if __name__ == '__main__':
    main()
