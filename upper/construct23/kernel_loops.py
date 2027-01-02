"""Find short body-preserving loops and measure their corner correction cost.

This is a constructive positive-only search. A collision of colored bodies
from the solved frame gives a loop fixing that colored body. It need not fix
individually labelled body sites. The loop can be reused on any state with
exactly this colored body. No global diameter conclusion follows.
"""
import argparse
from collections import Counter, deque
import heapq
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import allow, corner_tree, identity, play, solved, step, undo


def main(depth, limit, out):
    tick = time.monotonic()
    seen = {solved[24:]: ((), solved[:24])}
    loops = {}
    counts = Counter()
    states = 0

    def visit(s, word, last):
        nonlocal states
        states += 1
        if states > limit:
            raise RuntimeError('word limit exceeded')
        old = seen.get(s[24:])
        if old is None:
            seen[s[24:]] = (word, s[:24])
        elif old[1] != s[:24]:
            counts['different_corner_collisions'] += 1
            loop = word + tuple(undo(old[0]))
            perm = play(identity, loop)
            assert play(solved, loop)[24:] == solved[24:]
            key = perm[:24]
            if key != identity[:24]:
                prev = loops.get(key)
                if prev is None or (len(loop), loop) < (len(prev), prev):
                    loops[key] = loop
        if len(word) == depth:
            return
        for m in range(16):
            if last is None or allow[16 * last + m]:
                visit(step(s, MOVES[m]), word + (m,), m)

    from model import moves as MOVES
    visit(solved, (), None)
    # Include inverses explicitly. Retain the cheapest discovered witness per
    # corner permutation. All words stabilize the solved colored body.
    for word in list(loops.values()):
        inv = tuple(undo(word))
        key = play(identity, inv)[:24]
        prev = loops.get(key)
        if prev is None or (len(inv), inv) < (len(prev), prev):
            loops[key] = inv
    corner_set = corner_tree()
    for perm, word in loops.items():
        assert play(solved, word)[24:] == solved[24:]
        assert play(identity, word)[:24] == perm
    # Check the stronger site-permutation properties separately from color
    # preservation. Each discovered length-nine loop fixes every edge and
    # permutes centers only within their original face.
    edges_fixed = all(play(identity, w)[24:36] == identity[24:36]
                      for w in loops.values())
    face_local = all(all((p[i] - 36) // 3 == (i - 36) // 3
                         for i in range(36, 60))
                     for p in (play(identity, w) for w in loops.values()))
    perms = {identity[:24]}
    todo = deque(perms)
    while todo:
        c = todo.popleft()
        for p in loops:
            nxt = bytes(c[i] for i in p)
            if nxt not in perms:
                perms.add(nxt)
                if len(perms) > 100000:
                    raise RuntimeError('corner permutation limit exceeded')
                todo.append(nxt)
    # Dijkstra on the legal corner fiber, using only the discovered loops.
    distance = {solved[:24]: 0}
    queue = [(0, solved[:24])]
    edges = [(len(w), p) for p, w in loops.items()]
    while queue:
        d, c = heapq.heappop(queue)
        if distance[c] != d:
            continue
        for cost, p in edges:
            n = bytes(c[j] for j in p)
            assert n in corner_set
            nd = d + cost
            if nd < distance.get(n, 10**9):
                distance[n] = nd
                heapq.heappush(queue, (nd, n))
    out.mkdir(parents=True, exist_ok=False)
    words = sorted(loops.values(), key=lambda w: (len(w), w))
    (out / 'loops.tsv').write_text(''.join(
        f"{''.join(format(m, 'x') for m in w)}\n" for w in words))
    result = dict(depth=depth, word_limit=limit, visited_words=states,
                  distinct_bodies=len(seen), **counts,
                  distinct_corner_permutations=len(loops),
                  loop_length_histogram=dict(sorted(Counter(map(len, words)).items())),
                  corner_site_permutations=len(perms),
                  edges_fixed_pointwise=edges_fixed, centers_within_face=face_local,
                  reached_corners=len(distance), legal_corners=len(corner_set),
                  distance_histogram=dict(sorted(Counter(distance.values()).items())),
                  seconds=round(time.monotonic()-tick, 3),
                  scope='Positive loops at the solved colored body only. Distances use discovered loops with charged move lengths.')
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--depth', type=int, default=4)
    p.add_argument('--limit', type=int, default=800000)
    args = p.parse_args()
    assert 1 <= args.depth <= 5 and args.limit > 0
    main(args.depth, args.limit, args.output)
