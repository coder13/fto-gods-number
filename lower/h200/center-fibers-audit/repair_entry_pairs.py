"""Try short suffix replacements for archived entries touching named slices.

This is a bounded positive search. It cannot exclude other entry words.
"""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from operator import itemgetter
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from entry_pair_certificate import entry
from global_checker_interleaved_fiber import inv, mul
from global_checker_guard_slice_seeds import S
from global_checker_route import B, End
from model import allow, identity, moves, play, step, undo
from extend23 import check


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--width', type=int, default=4, choices=range(1, 6))
    ap.add_argument('--commute', action='store_true',
                    help='also expose suffixes by commuting turns past one another')
    ap.add_argument('--windows', action='store_true',
                    help='replace each contiguous window, including internal ones')
    ap.add_argument('--visible', action='store_true',
                    help='match full visible states to the B orbit instead of labelled actions')
    ap.add_argument('--holes', type=Path, help='write remaining positions as a TSV')
    ap.add_argument('--lift', type=int, default=0, choices=range(0, 3),
                    help='extend each found entry by this many turns before the B tail')
    ap.add_argument('--shortlex', action='store_true',
                    help='try verified rewrites on every route of cost at most 24')
    ap.add_argument('--compiled', action='store_true',
                    help='test state-independent corner/edge and center-color predicates')
    ap.add_argument('--rule-kind', choices=('all', 'unconditional', 'conditional'),
                    default='all', help='filter compiled rules by center conditions')
    args = ap.parse_args()
    assert not (args.commute and args.windows)
    assert not args.visible or args.windows
    assert not args.lift or args.visible
    assert not args.compiled or (args.visible and args.windows)
    assert args.compiled or args.rule_kind == 'all'
    start = time.monotonic()
    if args.shortlex:
        from shortlex_neighbor_pilot import decode, encode, reduce_word, rule_tables
        pair, extra = rule_tables()
    end = End(B)
    core = {p[:24]: i for i, p in enumerate(end.core)}
    trit = {p[24:36]: i for i, p in enumerate(end.trit)}
    def rank(p):
        c, t = core.get(p[:24]), trit.get(p[24:36])
        if c is None or t is None:
            return None
        if mul(end.core[c], end.trit[t]) != p:
            return None
        return 81*c+t

    @lru_cache(None)
    def relative_cores(c):
        ci = inv(end.core[c])
        return [core[mul(ci, p)[:24]] for p in end.core]

    def visible_ranker(x):
        cx = end.visible[x[:24]]
        table = bytearray(range(256))
        assert len(set(x[24:36])) == 12
        for i, v in enumerate(x[24:36], 24):
            table[v] = i
        table = bytes(table)
        def find(y):
            t = trit.get(y[24:36].translate(table))
            if t is None:
                return None
            cy = end.visible.get(y[:24])
            if cy is None:
                return None
            c = relative_cores(cx)[cy]
            p = mul(end.core[c], end.trit[t])
            return 81*c+t if mul(x, p) == y else None
        return find

    words = []
    def generate(w, p):
        words.append((w, p))
        if len(w) == args.width:
            return
        for m in range(16):
            if not w or allow[16*w[-1]+m]:
                generate(w+(m,), mul(p, moves[m]))
    generate((), identity)

    assert all(p[:24] in core for p in moves)
    rule_stats = Counter()
    patterns = set()
    @lru_cache(None)
    def compiled(segment, tail):
        original = play(identity, segment+tail)
        oi, after = inv(original), play(identity, tail)
        rules = []
        for replacement, v in words:
            h = mul(oi, mul(v, after))
            c, t = core.get(h[:24]), trit.get(h[24:36])
            if c is None or t is None:
                continue
            b = mul(end.core[c], end.trit[t])
            assert h[:36] == b[:36]
            # x*h and x*b agree exactly when these center colors agree.
            equal = tuple(sorted({tuple(sorted((h[i], b[i])))
                                  for i in range(36, 60) if h[i] != b[i]}))
            rules.append((81*c+t, replacement, equal))
            patterns.add(equal)
            rule_stats['conditional' if equal else 'unconditional'] += 1
        return tuple(rules)

    @lru_cache(None)
    def alternatives(segment, tail=()):
        u = play(identity, segment+tail)
        ui, tail_action = inv(u), play(identity, tail)
        out = {}
        for w, v in words:
            h = mul(ui, mul(v, tail_action))
            r = rank(h)
            if r is not None and (r not in out or len(w) < len(out[r])):
                out[r] = w
        return tuple(out.items())

    manifest = HERE.parent/'results/global-checker-guard-selected-slices.json'
    plan = json.loads(manifest.read_text())
    targets = {bytes.fromhex(o['representative']): i
               for i, o in enumerate(o for row in plan['rows'] for o in row['color_orbits'])}
    assert len(targets) == 24
    palette = itemgetter(*S[0])
    source = HERE.parent/'results/family-wave/mixed-aligned/receipts.tsv'
    rows, totals, sample, unresolved, shortened = [], Counter(), [], [], []
    applications, examples = Counter(), []
    for receipt_line, line in enumerate(source.open(), 1):
        t, v, u, w, raw = line.split()
        x, sx = entry(int(t), int(v), physical=False)
        # A B core fixes S[0]; each matching trit selects 11,520 states.
        hits = [(j, targets[bytes(palette(step(x, p)))])
                for j, p in enumerate(end.trit)
                if bytes(palette(step(x, p))) in targets]
        if not hits:
            continue
        y, sy = entry(int(u), int(w), physical=False)
        h1 = bytes.fromhex(raw)
        assert step(x, h1) == y
        r1 = rank(h1)
        assert r1 is not None and len(sx) == len(sy) == 13
        # Each extra route stores its action, cost, and a concrete solving word.
        routes = {0: tuple(sx), r1: tuple(sy)}
        visible_rank = visible_ranker(x) if args.visible else None
        for anchor, solution, base in ((x, sx, 0), (y, sy, r1)):
            forward = tuple(undo(solution))
            n = len(forward)
            if args.windows:
                windows = [(forward[:i], forward[i:i+args.width], forward[i+args.width:])
                           for i in range(n-args.width+1)]
            else:
                selections = (combinations(range(n), args.width) if args.commute
                              else [tuple(range(n-args.width, n))])
                windows = []
                for selected in selections:
                    chosen = set(selected)
                    # Moving selected turns to the end is legal when each crossed
                    # turn commutes. Test the actual permutations.
                    if any(mul(moves[forward[i]], moves[forward[j]]) !=
                           mul(moves[forward[j]], moves[forward[i]])
                           for i in selected for j in range(i+1, n) if j not in chosen):
                        continue
                    prefix = tuple(forward[i] for i in range(n) if i not in chosen)
                    segment = tuple(forward[i] for i in selected)
                    windows.append((prefix, segment, ()))
            for prefix, segment, tail in windows:
                if args.compiled:
                    for relative, replacement, equal in compiled(segment, tail):
                        kind = 'conditional' if equal else 'unconditional'
                        if args.rule_kind != 'all' and args.rule_kind != kind:
                            continue
                        if not all(anchor[a] == anchor[b] for a, b in equal):
                            continue
                        applications[kind] += 1
                        candidate = mul(anchor, mul(end.core[relative//81],
                                                    end.trit[relative%81]))
                        h = mul(mul(end.core[base//81], end.trit[base%81]),
                                mul(end.core[relative//81], end.trit[relative%81]))
                        r = rank(h)
                        assert r is not None
                        sol = tuple(undo(prefix+replacement+tail))
                        if r not in routes or len(sol) < len(routes[r]):
                            assert mul(x, h) == candidate
                            assert play(candidate, sol) in __import__('model').frames
                            routes[r] = sol
                            if equal and len(examples) < 8:
                                examples.append(dict(receipt_line=receipt_line,
                                    segment=segment, tail=tail, replacement=replacement,
                                    center_equalities=equal, b_rank=relative,
                                    anchor=anchor.hex()))
                    continue
                if args.visible:
                    goal = play(anchor, solution)
                    before = play(goal, prefix)
                    after = play(identity, tail)
                    for replacement, v in words:
                        candidate = mul(mul(before, v), after)
                        r = visible_rank(candidate)
                        if r is None:
                            continue
                        sol = tuple(undo(prefix+replacement+tail))
                        if r not in routes or len(sol) < len(routes[r]):
                            assert mul(x, mul(end.core[r//81], end.trit[r%81])) == candidate
                            assert play(candidate, sol) == goal
                            routes[r] = sol
                    continue
                for relative, replacement in alternatives(segment, tail):
                    h = mul(mul(end.core[base//81], end.trit[base%81]),
                            mul(end.core[relative//81], end.trit[relative%81]))
                    r = rank(h)
                    assert r is not None
                    sol = tuple(undo(prefix+replacement+tail))
                    if r not in routes or len(sol) < len(routes[r]):
                        assert play(anchor, end.path(relative)) == step(x, h)
                        assert play(step(x, h), sol) in __import__('model').frames
                        routes[r] = sol
        if args.lift:
            lifts = [(w, p) for w, p in words if 1 <= len(w) <= args.lift]
            for r0, sol0 in list(routes.items()):
                base_state = mul(x, mul(end.core[r0//81], end.trit[r0%81]))
                for w, p in lifts:
                    candidate = mul(base_state, p)
                    r = visible_rank(candidate)
                    sol = tuple(undo(w)) + sol0
                    if r is not None and (r not in routes or len(sol) < len(routes[r])):
                        assert play(candidate, sol) in __import__('model').frames
                        routes[r] = sol
        # Count only the selected trits. Each core gives one distinct state.
        # Compute cost via left multiplication by the inverse entry action.
        inverses = []
        for r, sol in routes.items():
            p = mul(end.core[r//81], end.trit[r%81])
            inverses.append((inv(p), sol))
        h1inv = inv(h1)
        for j, sid in hits:
            old = new = 0
            replayed = False
            for c in range(11520):
                g = mul(end.core[c], end.trit[j])
                d0 = min(len(sx)+end.depth[81*c+j],
                         len(sy)+end.depth[rank(mul(h1inv, g))])
                if d0 <= 21:
                    old += 1
                    new += 1
                    continue
                best = 255
                best_route = best_rank = None
                for hi, route in inverses:
                    r = rank(mul(hi, g))
                    assert r is not None
                    cost = len(route)+end.depth[r]
                    if cost < best:
                        best, best_route, best_rank = cost, route, r
                    if best <= 21:
                        new += 1
                        if not replayed:
                            z = step(x, g)
                            word = undo(end.path(r)) + list(route)
                            goal = check(z, word, 21)
                            sample.append(dict(receipt_line=receipt_line, slice=sid,
                                trit=j, core=c, state=z.hex(),
                                solution=''.join(format(m, 'x') for m in word),
                                goal_frame=__import__('model').frames.index(goal)))
                            replayed = True
                        break
                else:
                    if args.shortlex:
                        choices = []
                        for hi, route in inverses:
                            r = rank(mul(hi, g))
                            cost = len(route) + end.depth[r]
                            if cost <= 24:
                                choices.append((cost, r, route))
                        found = None
                        for _, r, route in sorted(choices, key=lambda v: v[0]):
                            word = undo(end.path(r)) + list(route)
                            direct, _ = reduce_word(encode(word), pair, extra, 21)
                            if direct is not None:
                                found = decode(direct)
                            else:
                                reverse, _ = reduce_word(encode(undo(word)), pair, extra, 21)
                                if reverse is not None:
                                    found = undo(decode(reverse))
                            if found is not None:
                                break
                        if found is not None:
                            z = mul(x, g)
                            check(z, found, 21)
                            shortened.append(dict(receipt_line=receipt_line, slice=sid,
                                trit=j, core=c, state=z.hex(),
                                solution=''.join(format(m, 'x') for m in found)))
                            new += 1
                            continue
                    if args.holes:
                        z = mul(x, g)
                        word = undo(end.path(best_rank)) + list(best_route)
                        assert len(word) == best
                        check(z, word, 23)
                        unresolved.append((receipt_line, sid, j, c, best, z.hex(),
                                           ''.join(format(m, 'x') for m in word)))
            assert new >= old
            rows.append(dict(receipt_line=receipt_line, slice=sid, trit=j, old=old, new=new,
                             routes=len(routes)))
            totals.update(dict(states=11520, old=old, new=new))
    if args.holes:
        with args.holes.open('w') as f:
            f.write('receipt_line\tslice\ttrit\tcore\tbest_cost\tstate\tsolution\n')
            for row in unresolved:
                f.write('\t'.join(map(str, row))+'\n')
    print(json.dumps(dict(receipts_sha256=sha256(source.read_bytes()).hexdigest(),
        manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
        width=args.width, commute=args.commute, windows=args.windows, visible=args.visible,
        lift=args.lift, shortlex=args.shortlex, compiled=args.compiled,
        compiled_rules=dict(rule_stats), equality_patterns=len(patterns),
        rule_kind=args.rule_kind, applications=dict(applications), rule_examples=examples,
        words=len(words),
        suffix_queries=alternatives.cache_info()._asdict(), intersections=len(rows),
        totals=dict(totals), marginal=totals['new']-totals['old'],
        holes=totals['states']-totals['new'], rows=rows, samples=sample,
        dual_replayed_intersections=len(sample), shortlex_witnesses=shortened,
        seconds=time.monotonic()-start,
        scope='Exact within selected archived block/trit intersections for the '
              'chosen local replacements and B-only tails. No global novelty claim.'), indent=2))


if __name__ == '__main__':
    main()
