"""Bound routes through a body one turn from a goal, with arbitrary corners."""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import tempfile

from corner_route_palette_capacity import (
    HERE, S, allow, frames, group_actions, identity, moves, play, solved, step, undo,
    convert, native_end, physical_maps, physical_play, stickers32,
)


def neighbor_budgets(corners, half=5):
    base = step(solved, moves[0])
    neighbors = {step(f, m)[24:] for f in frames for m in moves}
    reached = set()
    for p, c in group_actions():
        target = step(c, step(base, p))[24:]
        if target in neighbors and target not in reached:
            assert sorted(p[:24]) == list(range(24))
            assert {bytes(c[x[p[i]]] for i in range(24)) for x in corners} == corners
            reached.add(target)
    assert reached == neighbors
    perms = {identity: ()}
    layer = [identity]
    for d in range(1, half + 1):
        following = []
        for p in layer:
            for m, turn in enumerate(moves):
                q = step(p, turn)
                if q not in perms:
                    perms[q] = perms[p] + (m,)
                    following.append(q)
        layer = following
    starts = defaultdict(list)
    for p, word in perms.items():
        body = bytes(base[i] for i in p[24:])
        starts[body].append((bytes(p.index(i) for i in range(24)), word))
    best = {}
    for goal, f in enumerate(frames):
        for p, v in perms.items():
            matches = starts.get(bytes(f[i] for i in p[24:]))
            if matches is None:
                continue
            corner = bytes(f[i] for i in p[:24])
            for inv, u in matches:
                c = bytes(corner[i] for i in inv)
                assert c in corners
                cost = len(u) + len(v)
                if cost < best.get(c, (2 * half + 1,))[0]:
                    best[c] = cost, u + tuple(undo(v)), goal
    geo = physical_maps()
    goals = {convert.project(y): y for r in stickers32.frames()
             for y in [step(stickers32.SOLVED, r)]}
    witnesses = []
    for c, (cost, word, goal) in sorted(best.items()):
        x = c + base[24:]
        assert len(word) == cost and play(x, word) == frames[goal]
        assert native_end(x, word) == frames[goal]
        end = goals[frames[goal]]
        start = physical_play(end, undo(word), geo)
        assert convert.project(start) == x and physical_play(start, word, geo) == end
        witnesses.append(dict(corner=c.hex(), cost=cost, word=''.join(format(m, 'x') for m in word),
                              goal=goal))
    return [sum(w['cost'] <= t for w in witnesses) for t in range(2 * half + 1)], witnesses, len(neighbors)


def main():
    from corner_route_palette_capacity import corner_distances
    dist = corner_distances()
    budgets, witnesses, neighbors = neighbor_budgets(set(dist))
    original = json.loads((HERE / 'corner-route-palette-capacity.json').read_text())
    manifest = json.loads((HERE.parent / 'results/global-checker-guard-selected-slices.json').read_text())
    reps = [(r['side'], bytes.fromhex(o['representative']))
            for r in manifest['rows'] for o in r['color_orbits']]
    starts = [step(f, m) for f in frames for m in moves]
    for p, c in group_actions():
        pi = bytes(p.index(i) for i in range(60))
        assert {step(pi, step(m, p)) for m in moves} == set(moves)
        assert {step(c, step(f, p)) for f in frames} == set(frames)
    colors = [sorted({solved[i] for i in s}) for s in S]
    def encode(side, row):
        return ''.join(str(colors[side].index(v)) for v in row)
    lines = ['2 23', ' '.join(map(str, allow))]
    for side, sites in enumerate(S):
        lookup = {v: i for i, v in enumerate(sites)}
        assert all({p[i] for i in sites} == set(sites) for p in moves)
        for p in moves:
            lines.append(' '.join(str(lookup[p[i]]) for i in sites))
        lines.append(str(len(starts)))
        lines.extend(encode(side, (f[i] for i in sites)) for f in starts)
        targets = [(i, r) for i, (s, r) in enumerate(reps) if s == side]
        lines.append(str(len(targets)))
        lines.extend(f'{i} {encode(side, r)}' for i, r in targets)
    with tempfile.TemporaryDirectory(prefix='fto-near-body-') as tmp:
        exe = Path(tmp) / 'count'
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'corner_route_palette_dp.cpp'),
                        '-o', str(exe)], check=True)
        run = subprocess.run([str(exe)], input='\n'.join(lines) + '\n', text=True,
                             capture_output=True, check=True)
    words = [[0] * 24 for _ in reps]
    for line in run.stdout.splitlines():
        side, depth, rid, count = map(int, line.split())
        assert reps[rid][0] == side
        words[rid][depth] = count
    for side, sites in enumerate(S):
        for d in (0, 1, 2):
            direct = defaultdict(int)
            def visit(x, last, left):
                if not left:
                    direct[bytes(x[i] for i in sites)] += 1
                    return
                for m, turn in enumerate(moves):
                    if last is None or allow[16 * last + m]:
                        visit(step(x, turn), m, left - 1)
            for f in starts:
                visit(f, None, d)
            for rid, (s, target) in enumerate(reps):
                if s == side:
                    assert words[rid][d] == direct[target]
    effective = original['corner_projection_eligible_by_budget'][:]
    for t, n in enumerate(budgets):
        effective[t] = min(effective[t], n)
    population = int(original['population_per_slice'])
    rows = []
    for rid, (side, target) in enumerate(reps):
        assert original['slices'][rid]['target'] == target.hex()
        total = 0
        bounds = []
        for k in range(24):
            total += words[rid][k] * effective[23-k]
            bounds.append(total)
        both = [n + int(v) for n, v in zip(bounds, original['slices'][rid]['costed_upper'])]
        rows.append(dict(slice=rid, side=side, target=target.hex(),
                         neighbor_upper=[str(n) for n in bounds],
                         solved_or_neighbor_upper=[str(n) for n in both]))
    print(json.dumps(dict(population_per_slice=str(population), distinct_neighbor_bodies=neighbors,
                          neighbor_pairs=len(starts), neighbor_correction_budgets=budgets,
                          correction_witnesses=witnesses, effective_budgets=effective,
                          slices=rows,
                          scope='Upper bounds, with collisions, for routes passing through a body one '
                                'turn from a goal, with arbitrary corners. Tail budgets above ten '
                                'use only corner projection. The union also includes solved bodies. '
                                'Exceeding the population gives no coverage guarantee.'), indent=2))


if __name__ == '__main__':
    main()
