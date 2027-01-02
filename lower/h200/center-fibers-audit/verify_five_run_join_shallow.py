"""Compare the five-run target join with exhaustive full-state BFS through depth 5."""
from collections import defaultdict
from pathlib import Path
from time import monotonic
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_five_run_join import Transport, join
from global_checker_five_run_preflight import edge_index
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv
from global_checker_route import A, B, End
from model import moves, play, rotations, solved, step


def main():
    start = monotonic()
    rng = random.Random(20270104)
    side_colors = [{solved[i] for i in sites} for sites in S]
    targets = []
    bodies = set()
    for attempt in range(100000):
        # Alternate faces to exercise both starting sides and all five runs.
        side = attempt % 2
        word = [rng.choice([f + delta for f in (A, B)[(side+j)%2]
                            for delta in (0, 8)]) for j in range(5)]
        state = step(play(solved, word), rotations[(attempt // 2) % 12])
        if any({state[i] for i in sites} != side_colors[s] for s, sites in enumerate(S)):
            continue
        if state[24:] in bodies:
            continue
        bodies.add(state[24:])
        targets.append((state, word))
        if len(targets) == 4:
            break
    assert len(targets) == 4, 'could not construct the declared controls'
    # Compare all corners for each body, including matches in every goal frame.
    wanted = defaultdict(list)
    for ti, (t, _) in enumerate(targets):
        for r in rotations:
            wanted[step(t, inv(r))[24:]].append((ti, r))
    a, b = End(A), End(B)
    transports = [Transport(end, S[s]) for s, end in enumerate((a, b))]
    corners = sorted(step(solved, p)[:24] for p in a.core)
    ids = {v: i for i, v in enumerate(corners)}
    expected = [{} for _ in targets]
    visited = {solved}
    frontier = {solved}
    for depth in range(6):
        for x in frontier:
            for ti, r in wanted.get(x[24:], ()):
                y = step(x, r)
                ix = ids[y[:24]]
                expected[ti][ix] = min(expected[ti].get(ix, 99), depth)
        if depth < 5:
            nxt = {step(x, m) for x in frontier for m in moves} - visited
            visited.update(nxt)
            frontier = nxt
    actual = [{} for _ in targets]
    for side, (left, right) in enumerate(((a, b), (b, a))):
        index = edge_index(left, right)
        for ti, (t, _) in enumerate(targets):
            found, _ = join(t, left, right, side, index, transports, 5, ids)
            for ix, (cost, _) in found.items():
                actual[ti][ix] = min(actual[ti].get(ix, 99), cost)
        del index
    assert actual == expected, [
        (i, len(actual[i]), len(expected[i]), len(actual[i].keys() ^ expected[i].keys()))
        for i in range(len(targets)) if actual[i] != expected[i]]
    print(json.dumps(dict(depth=5, seed=20270104, bfs_states=len(visited),
        controls=[dict(state=t.hex(), planted_word=w, matched_corners=len(actual[i]))
                  for i, (t, w) in enumerate(targets)],
        seconds=round(monotonic()-start, 3),
        scope='Exact equality through depth five on four planted bodies, all corners and '
              'goal frames. This checks the restricted join at shallow depth only.'), indent=2))


if __name__ == '__main__':
    main()
