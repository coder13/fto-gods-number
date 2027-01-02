"""Audit a proposed set of exceptional full-state orbits on fixed side 0.

The plan supplies cases, optional 21-turn witnesses and optional direct
bypasses. The result is conditional on 21-turn coverage outside the exceptions
and the project's universal two-turn entrance theorem.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from joint_exceptions import (SIDE, MANIFEST, apply, inverse, palette, rename_word)
from model import frames, group_actions, identity, moves, step
from extend23 import check as physical_check
from single_target import check_solution, read_case


def main(plan_path, only):
    plan_path = plan_path.resolve()
    plan = json.loads(plan_path.read_text())
    root = plan_path.parent
    entries = [e for e in plan['exceptions'] if not only or e['name'] in only]
    names = [e['name'] for e in entries]
    assert names and len(set(names)) == len(names) and (not only or set(names) == only)
    group = group_actions()
    fixed = [(p, c) for p, c in group if {p[i] for i in SIDE} == set(SIDE)]
    opposite = set(range(36, 60)) - set(SIDE)
    assert len(group) == 576 and len(fixed) == 288
    for p, c in group:
        assert {p[i] for i in SIDE} in (set(SIDE), opposite)
        assert {apply(f, (p, c)) for f in frames} == set(frames)
        assert {step(inverse(p), step(m, p)) for m in moves} == set(moves)
    assert sha256(MANIFEST.read_bytes()).hexdigest() == '2d5b65991afa493ae649a6c415125f12c57c249ff163b02851ef6a5a36bed0dd'
    manifest = json.loads(MANIFEST.read_text())
    assert all(r['side'] == 0 for r in manifest['rows'])
    chosen = [bytes.fromhex(o['representative']) for r in manifest['rows'] for o in r['color_orbits']]
    selected = {bytes(c[z[SIDE.index(p[i])]] for i in SIDE) for z in chosen for p, c in fixed}
    assert len(selected) == 6912

    states, solutions, transports, deleted = [], {}, [], {}
    for i, entry in enumerate(entries):
        path = root / entry['case']
        name, x, _, _ = read_case(path)
        assert name == names[i]
        states.append(x)
        t = {apply(x, g): g for g in group}
        assert not set(t) & set().union(*(set(u) for u in transports))
        transports.append(t)
        for z in t:
            if palette(z) in selected:
                assert z not in deleted
                deleted[z] = i
        if entry.get('witness21'):
            w = json.loads((root / entry['witness21']).read_text())['witness']
            word = [int(c, 16) for c in w['solution']]
            assert check_solution(path, word, 21) == w
            solutions[i] = word

    bypasses = {}
    for filename in plan.get('bypasses', []):
        for row in json.loads((root / filename).read_text()):
            x = bytes.fromhex(row['start'])
            word = [int(c, 16) for c in row['word']]
            physical_check(x, word, 23)
            for p, c in fixed:
                bypasses.setdefault(apply(x, (p, c)), (p, word))

    words = {identity: ()}
    for i, m in enumerate(moves):
        words.setdefault(m, (i,))
    for i, a in enumerate(moves):
        for j, b in enumerate(moves):
            words.setdefault(step(a, b), (i, j))
    assert len(words) == 225
    actions = sorted(words)
    backward = [inverse(a) for a in actions]
    seen, histogram, coverage, certificates = set(), Counter(), Counter(), []
    endpoint_seen = set()
    for y in sorted(deleted):
        # One representative per G0 orbit of deleted endpoints suffices.
        if y in endpoint_seen:
            continue
        endpoint_seen.update(apply(y, g) for g in fixed)
        for a in backward:
            x = step(y, a)
            if x in seen:
                continue
            images = {apply(x, g) for g in fixed}
            assert not images & seen
            seen.update(images)
            mask, outside, route = 0, False, None
            for b in actions:
                z = step(x, b)
                if palette(z) not in selected:
                    continue
                if z not in deleted:
                    outside = True
                    continue
                i = deleted[z]
                mask |= 1 << i
                if i in solutions and route is None:
                    route = (b, z, i)
            assert mask
            if outside:
                continue
            histogram[mask] += len(images)
            if route is not None:
                b, z, i = route
                p, c = transports[i][z]
                assert apply(states[i], (p, c)) == z
                word = list(words[b]) + rename_word(p, solutions[i])
                status = 'via_21'
            elif x in bypasses:
                p, word = bypasses[x]
                word = rename_word(p, word)
                status = 'direct_bypass'
            else:
                word, status = None, 'unresolved'
            if word is not None:
                physical_check(x, word, 23)
            coverage[status] += len(images)
            certificates.append(dict(start=x.hex(), orbit_size=len(images), status=status,
                                     arrivals=[n for i, n in enumerate(names) if mask >> i & 1],
                                     word=None if word is None else ''.join(format(m, 'x') for m in word)))
    assert endpoint_seen == set(deleted)
    assert sum(coverage.values()) == sum(histogram.values())
    return dict(exceptions=names, fixed_side=0, deleted_endpoints=len(deleted),
                lost_starts=sum(histogram.values()), coverage=dict(coverage),
                arrival_masks=[dict(names=[n for i, n in enumerate(names) if mask >> i & 1], count=count)
                               for mask, count in sorted(histogram.items())], certificates=certificates,
                scope='Conditional gate only. All T outside the listed orbits still requires a 21-turn proof.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('plan', type=Path)
    parser.add_argument('--only', help='Comma-separated subset of exception names')
    args = parser.parse_args()
    print(json.dumps(main(args.plan, set(args.only.split(',')) if args.only else None), indent=2))
