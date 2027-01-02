"""Bound first entrances into the solved-body or one-turn-neighbor region."""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import tempfile

from corner_route_palette_capacity import (
    HERE, S, allow, frames, group_actions, moves, solved, step,
)


def main():
    near = json.loads((HERE / 'near-body-route-capacity.json').read_text())
    base = json.loads((HERE / 'corner-route-palette-capacity.json').read_text())
    manifest = json.loads((HERE.parent / 'results/global-checker-guard-selected-slices.json').read_text())
    reps = [(r['side'], bytes.fromhex(o['representative']))
            for r in manifest['rows'] for o in r['color_orbits']]
    solved_bodies = {f[24:] for f in frames}
    neighbor_bodies = {step(f, m)[24:] for f in frames for m in moves}
    region = solved_bodies | neighbor_bodies
    assert len(solved_bodies) == 12 and len(neighbor_bodies) == 192
    assert not solved_bodies & neighbor_bodies
    # A shortest entrance that ends at a solved body is either at depth zero
    # or already passed through a neighbor one move earlier. A positive-depth
    # first entrance therefore ends at a neighbor and its reverse first move
    # must leave the entire region.
    horizon = 3
    starts = []
    short = [defaultdict(int) for _ in range(horizon)]
    targets = {(side, target): i for i, (side, target) in enumerate(reps)}
    def extend(x, word):
        length = len(word)
        if length < horizon:
            for side, sites in enumerate(S):
                rid = targets.get((side, bytes(x[i] for i in sites)))
                if rid is not None:
                    short[length][rid] += 1
        else:
            starts.append((x, word[-1]))
            return
        for n, turn in enumerate(moves):
            if word and not allow[16 * word[-1] + n]:
                continue
            y = step(x, turn)
            if y[24:] not in region:
                extend(y, word + (n,))
    for f in frames:
        for m in moves:
            extend(step(f, m), ())
    for p, c in group_actions():
        assert {step(c, step(f, p))[24:] for f in frames} == solved_bodies
        assert {step(c, step(step(f, m), p))[24:] for f in frames for m in moves} == neighbor_bodies
    colors = [sorted({solved[i] for i in s}) for s in S]
    def encode(side, row):
        return ''.join(str(colors[side].index(v)) for v in row)
    # The counter retains the first exit move as the previous letter,
    # enforcing the same normalization across the first seam.
    lines = [f'2 {23 - horizon}', ' '.join(map(str, allow))]
    for side, sites in enumerate(S):
        lookup = {v: i for i, v in enumerate(sites)}
        assert all({p[i] for i in sites} == set(sites) for p in moves)
        for p in moves:
            lines.append(' '.join(str(lookup[p[i]]) for i in sites))
        lines.append(str(len(starts)))
        lines.extend(f'{last} {encode(side, (f[i] for i in sites))}' for f, last in starts)
        targets = [(i, r) for i, (s, r) in enumerate(reps) if s == side]
        lines.append(str(len(targets)))
        lines.extend(f'{i} {encode(side, r)}' for i, r in targets)
    with tempfile.TemporaryDirectory(prefix='fto-first-exit-') as tmp:
        exe = Path(tmp) / 'count'
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'first_exit_palette_dp.cpp'),
                        '-o', str(exe)], check=True)
        run = subprocess.run([str(exe)], input='\n'.join(lines) + '\n', text=True,
                             capture_output=True, check=True)
    words = [[0] * (24 - horizon) for _ in reps]
    for line in run.stdout.splitlines():
        side, depth, rid, count = map(int, line.split())
        assert reps[rid][0] == side
        words[rid][depth] = count
    # Directly check the first two suffix layers.
    for side, sites in enumerate(S):
        for d in (0,):
            direct = defaultdict(int)
            def visit(x, last, left):
                if not left:
                    direct[bytes(x[i] for i in sites)] += 1
                    return
                for m, turn in enumerate(moves):
                    if last is None or allow[16 * last + m]:
                        visit(step(x, turn), m, left - 1)
            for x, last in starts:
                visit(x, last, d)
            for rid, (s, target) in enumerate(reps):
                if s == side:
                    assert words[rid][d] == direct[target]
    population = int(base['population_per_slice'])
    corner_count = len(__import__('model').corner_tree())
    effective = near['effective_budgets']
    # At depth zero both solved and neighbor bodies are permitted.
    # Each admits at most the full corner projection.
    frame_neighbors = list(frames) + [step(f, m) for f in frames for m in moves]
    rows = []
    for rid, (side, target) in enumerate(reps):
        initial = corner_count * sum(bytes(f[i] for i in S[side]) == target
                                     for f in frame_neighbors)
        total = initial
        bounds = [total]
        counts = [short[k][rid] if k < horizon else words[rid][k - horizon]
                  for k in range(1, 24)]
        for k, count in enumerate(counts, 1):
            total += count * effective[23 - k]
            bounds.append(total)
        rows.append(dict(slice=rid, side=side, target=target.hex(), initial_upper=str(initial),
                         exit_word_counts=[str(n) for n in counts],
                         upper=[str(n) for n in bounds]))
    print(json.dumps(dict(population_per_slice=str(population), exit_starts=len(starts), exit_horizon=horizon,
                          slices=rows, scope='Upper bound on solutions of at most 23 moves '
                          'that enter the solved-body or one-turn-neighbor region by k. '
                          'Uses the earliest entrance, excludes reverse first steps within the '
                          'region, and counts globally locally-normalized words with collisions.'), indent=2))


if __name__ == '__main__':
    main()
