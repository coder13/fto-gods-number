"""Exact target-conditioned coverage for a fixed face sequence with +/-/skip.

This is a restricted generator, not a distance search. The face sequence is
obtained from a pinned solution. Each slot may be omitted or turned in either
direction. A body-key meet preserves all half words and all corner actions.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import itertools
import json
from pathlib import Path
from time import perf_counter

from model import corner_tree, frames, identity, moves, play, step, undo
from extend23 import check

HERE = Path(__file__).resolve().parent
TARGET = HERE / 'global-checker-body-corner-target.tsv'


def walk(start, skeleton):
    def visit(state, i, word):
        if i == len(skeleton):
            yield state, word
            return
        yield from visit(state, i+1, word)
        face = skeleton[i] % 8
        for m in (face, face ^ 8):
            yield from visit(step(state, moves[m]), i+1, word+(m,))
    yield from visit(start, 0, ())


def meet(target, skeleton, goals, corners):
    cut = (len(skeleton)+1)//2
    left = defaultdict(list)
    for s, w in walk(target, skeleton[:cut]):
        left[s[24:]].append(w)
    matches = 0
    winners = {}
    by_goal = Counter()
    # Reverse the face order. Both signs are allowed, so undo maps the
    # reverse assignments bijectively onto the forward suffix assignments.
    for f, goal in enumerate(goals):
        for s, rev in walk(goal, tuple(reversed(skeleton[cut:]))):
            for u in left.get(s[24:], ()):
                matches += 1
                w = u + tuple(undo(rev))
                p = play(identity, w)[:24]
                c = bytearray(24)
                for i, j in enumerate(p):
                    c[j] = goal[i]
                c = bytes(c)
                if c not in corners:
                    continue
                x = c + target[24:]
                assert play(x, w) == goal
                by_goal[f] += 1
                if c not in winners or (len(w), w, f) < (len(winners[c][1]), winners[c][1], winners[c][0]):
                    winners[c] = (f, w)
    return winners, matches, by_goal, len(left)


def brute_control():
    # Compare the complete corner->minimum price map to literal enumeration
    # on a short planted instance, using all physical goal frames.
    sk = (1, 10, 3, 12, 0)
    x = play(frames[0], tuple(reversed(sk)))
    corners = set(corner_tree())
    got, _, _, _ = meet(x, sk, frames, corners)
    expected = {}
    options = [(None, m % 8, (m % 8) ^ 8) for m in sk]
    for assignment in itertools.product(*options):
        w = tuple(m for m in assignment if m is not None)
        for goal in frames:
            candidate = play(goal, undo(w))
            if candidate[24:] == x[24:] and candidate[:24] in corners:
                c = candidate[:24]
                assert play(c + x[24:], w) == goal
                expected[c] = min(expected.get(c, 99), len(w))
    assert {c:len(w) for c, (_, w) in got.items()} == expected
    assert x[:24] in got


def main():
    start = perf_counter()
    brute_control()
    label, ident, h, text = TARGET.read_text().split()
    target = bytes.fromhex(h)
    known = tuple(int(c,16) for c in text)
    assert label == 'B04' and len(known) == 21 and play(target, known) in frames
    assert check(target, known, 21) in frames
    corners = set(corner_tree())
    setup = perf_counter()
    winners, pairs, by_goal, keys = meet(target, known, frames, corners)
    joined = perf_counter()
    assert target[:24] in winners
    rows = []
    for i, (c, (f, w)) in enumerate(sorted(winners.items())):
        x = c + target[24:]
        assert len(w) <= 21 and play(x, w) == frames[f]
        # Every positive gets native replay; independently replay a spread.
        assert check(x, w, 21) == frames[f]
        rows.append(c.hex()+'\t'+str(f)+'\t'+''.join(format(m,'x') for m in w)+'\n')
    out = HERE/'results/global-checker-face-skeleton.tsv.gz'
    with gzip.GzipFile(filename=str(out),mode='wb',mtime=0) as z:
        z.write(''.join(rows).encode())
    report = dict(scope='One B04 literal body; fixed known 21-slot face skeleton, '
        'each slot either sign or omitted. Exact union for this grammar only.',
        target_sha256=sha256(TARGET.read_bytes()).hexdigest(), label=label, id=ident,
        skeleton=text, slots=len(known), slot_assignments=3**len(known),
        assignments_per_side=[3**11,3**10],
        body_keys_left=keys, raw_body_join_pairs=pairs, pairs_by_goal=dict(sorted(by_goal.items())),
        corner_population=len(corners), covered=len(winners), residual=len(corners)-len(winners),
        witnessed_costs=dict(sorted(Counter(len(w) for f,w in winners.values()).items())),
        shallow_brute_control=True, known_target_covered=True,
        setup_seconds=round(setup-start,3), join_seconds=round(joined-setup,3),
        total_seconds=round(perf_counter()-start,3),
        witness_sha256=sha256(out.read_bytes()).hexdigest())
    (HERE/'results/global-checker-face-skeleton.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    main()
