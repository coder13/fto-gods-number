"""Bound solved-body/corner-correction routes on the 24 named center slices.

Counts locally normalized face-turn words. Requires a C++17 compiler.
"""
from collections import defaultdict, deque
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import allow, frames, group_actions, identity, moves, play, solved, step, undo
from global_checker_guard_slice_seeds import S
from audit_rows import native_end, physical_maps, physical_play, convert, stickers32


def corner_distances():
    # Every reachable corner row is included, even when its body is unsolved.
    perms = [p[:24] for p in moves]
    seen = {solved[:24]}
    queue = deque(seen)
    while queue:
        x = queue.popleft()
        for p in perms:
            y = bytes(x[i] for i in p)
            if y not in seen:
                seen.add(y)
                queue.append(y)
    assert len(seen) == 11520
    goals = {f[:24] for f in frames}
    assert goals <= seen
    distance = {x: 0 for x in goals}
    queue = deque(goals)
    while queue:
        x = queue.popleft()
        for p in perms:
            y = bytes(x[i] for i in p)
            if y not in distance:
                distance[y] = distance[x] + 1
                queue.append(y)
    assert set(distance) == seen
    return distance


def body_return_budgets(distance, half=5):
    """Count corners correctable from a solved body within 2*half moves.

    A paired symmetry maps any solved frame to any other while preserving
    moves and the corner projection. One starting body therefore suffices.
    """
    corners = set(distance)
    transport = {}
    for p, c in group_actions():
        f = step(c, step(solved, p))
        if f in frames and f not in transport:
            assert sorted(p[:24]) == list(range(24))
            assert {bytes(c[x[p[i]]] for i in range(24)) for x in corners} == corners
            transport[f] = (p, c)
    assert set(transport) == set(frames)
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
        body = bytes(solved[i] for i in p[24:])
        inv_corner = bytes(p.index(i) for i in range(24))
        starts[body].append((inv_corner, word))
    best = {}
    for goal, f in enumerate(frames):
        for p, v in perms.items():
            body = bytes(f[i] for i in p[24:])
            matches = starts.get(body)
            if matches is None:
                continue
            corner = bytes(f[i] for i in p[:24])
            for inv, u in matches:
                c = bytes(corner[i] for i in inv)
                assert c in corners
                cost = len(u) + len(v)
                if cost < best.get(c, (2 * half + 1,))[0]:
                    best[c] = (cost, u + tuple(undo(v)), goal)
    geo = physical_maps()
    geometric_goals = {convert.project(y): y for r in stickers32.frames()
                       for y in [step(stickers32.SOLVED, r)]}
    witnesses = []
    for c, (cost, word, goal) in sorted(best.items()):
        x = c + solved[24:]
        assert len(word) == cost and play(x, word) == frames[goal]
        assert native_end(x, word) == frames[goal]
        end = geometric_goals[frames[goal]]
        start = physical_play(end, undo(word), geo)
        assert convert.project(start) == x and physical_play(start, word, geo) == end
        witnesses.append(dict(corner=c.hex(), cost=cost, word=''.join(format(m, 'x') for m in word),
                              goal=goal))
    budgets = [sum(row['cost'] <= t for row in witnesses) for t in range(2 * half + 1)]
    assert budgets[0] == 1
    return budgets, len(perms), witnesses


def main():
    manifest = json.loads((HERE.parent / 'results/global-checker-guard-selected-slices.json').read_text())
    reps = [(r['side'], bytes.fromhex(o['representative']))
            for r in manifest['rows'] for o in r['color_orbits']]
    assert len(reps) == 24
    # The full move alphabet is inverse closed. The paired group permutes moves
    # and goals, so taking its images of this route class stays in the class.
    for p, c in group_actions():
        pi = bytes(p.index(i) for i in range(60))
        assert {step(pi, step(m, p)) for m in moves} == set(moves)
        assert {step(c, step(f, p)) for f in frames} == set(frames)
    for i, a in enumerate(moves):
        for j, b in enumerate(moves):
            if i % 8 == j % 8:
                assert step(a, b) in (identity, *moves)
            elif not allow[16 * i + j]:
                assert step(a, b) == step(b, a) and i % 8 > j % 8
    colors = [sorted({solved[i] for i in s}) for s in S]
    def encode(s, row):
        return ''.join(str(colors[s].index(v)) for v in row)
    lines = ['2 23', ' '.join(map(str, allow))]
    for side, sites in enumerate(S):
        lookup = {v: i for i, v in enumerate(sites)}
        assert all({p[i] for i in sites} == set(sites) for p in moves)
        for p in moves:
            lines.append(' '.join(str(lookup[p[i]]) for i in sites))
        lines.append(str(len(frames)))
        lines.extend(encode(side, (f[i] for i in sites)) for f in frames)
        selected = [(i, r) for i, (s, r) in enumerate(reps) if s == side]
        lines.append(str(len(selected)))
        lines.extend(f'{i} {encode(side, r)}' for i, r in selected)
    with tempfile.TemporaryDirectory(prefix='fto-corner-palette-') as tmp:
        exe = Path(tmp) / 'count'
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'corner_route_palette_dp.cpp'),
                        '-o', str(exe)], check=True)
        run = subprocess.run([str(exe)], input='\n'.join(lines) + '\n',
                             text=True, capture_output=True, check=True)
    words = [[0] * 24 for _ in reps]
    for line in run.stdout.splitlines():
        side, depth, rid, count = map(int, line.split())
        assert reps[rid][0] == side
        words[rid][depth] = count
    # Independently replay the first two locally normalized word layers.
    for side, sites in enumerate(S):
        for d in (0, 1, 2):
            counts = {}
            def visit(x, word):
                if len(word) == d:
                    key = bytes(x[i] for i in sites)
                    counts[key] = counts.get(key, 0) + 1
                    return
                for m, p in enumerate(moves):
                    if not word or allow[16 * word[-1] + m]:
                        visit(step(x, p), word + (m,))
            for f in frames:
                visit(f, ())
            for rid, (s, target) in enumerate(reps):
                if s == side:
                    assert words[rid][d] == counts.get(target, 0)
    dist = corner_distances()
    corner_only = [sum(d <= budget for d in dist.values()) for budget in range(24)]
    returns, half_permutations, witnesses = body_return_budgets(dist)
    eligible = corner_only.copy()
    for t, n in enumerate(returns):
        eligible[t] = min(eligible[t], n)
    population = 369600 * 11520 * 239500800
    rows = []
    for rid, (side, target) in enumerate(reps):
        costed = []
        uncosted = []
        n = u = 0
        for d in range(24):
            n += words[rid][d] * eligible[23-d]
            u += words[rid][d] * 11520
            costed.append(n)
            uncosted.append(u)
        first = lambda bounds: next((d for d, x in enumerate(bounds) if x >= population), None)
        rows.append(dict(slice=rid, side=side, target=target.hex(),
                         first_inconclusive_costed=first(costed),
                         first_inconclusive_uncosted=first(uncosted),
                         word_counts=[str(n) for n in words[rid]],
                         costed_upper=[str(n) for n in costed],
                         uncosted_upper=[str(n) for n in uncosted]))
    print(json.dumps(dict(population_per_slice=str(population),
                          corner_projection_eligible_by_budget=corner_only,
                          body_return_eligible_by_budget=returns,
                          half_word_permutations=half_permutations,
                          body_return_witnesses=witnesses,
                          effective_eligible_by_budget=eligible,
                          slices=rows,
                          scope='Upper bounds on distinct states for any solved-body/corner-correction route, '
                          'including all paired symmetry images, with maximum prefix length k. '
                          'Locally normalized words and corner choices are counted with collisions. '
                          'For tail budgets up to ten, meet-in-the-middle counts corner rows ' 
                          'that can reach any full goal with the body restored. For larger ' 
                          'budgets corner projection distance is a necessary lower bound. '
                          'Inconclusive does not establish coverage.'), indent=2))


if __name__ == '__main__':
    main()
