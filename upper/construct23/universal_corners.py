"""Reproduce body-site-fixed corner corrections from conjugated local loops.

Positive certificates only. Costs are raw turn counts, with no cancellation
credit. The optional comparison checks a separately produced catalogue.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import identity, solved, play, undo
from extend23 import check
from corner_returns import simplify


def word(s):
    return tuple(int(c, 16) for c in s)


def fmt(w):
    return ''.join(format(m, 'x') for m in w)


def center_inverse(p):
    return bytes(p.index(i) for i in range(36, 60))


def build(depth):
    loops = [word(s) for s in (HERE / 'corner-loops/loops.tsv').read_text().splitlines()]
    cycles = json.loads((ROOT / 'lower/h200/repeated_edge/center-three-cycles-v1.json').read_text())
    corrections = {}
    for _, _, _, text in cycles:
        w = word(text)
        p = play(identity, w)
        assert p[:36] == identity[:36]
        key = p[36:]
        if key not in corrections or (len(w), w) < (len(corrections[key]), corrections[key]):
            corrections[key] = w
    assert len(corrections) == 880
    conjugators = [()]
    for d in range(1, depth + 1):
        conjugators.extend(p + (m,) for p in list(conjugators) if len(p) == d - 1
                           for m in range(16) if not p or p[-1] % 8 != m % 8)
    best = {}
    tested = eligible = 0
    for p in conjugators:
        for i, loop in enumerate(loops):
            tested += 1
            v = p + loop + tuple(undo(p))
            action = play(identity, v)
            assert action[24:36] == identity[24:36]
            c = corrections[center_inverse(action)]
            raw = v + c
            w = tuple(simplify(raw))
            assert play(identity, w) == play(identity, raw)
            if len(w) > 23:
                continue
            eligible += 1
            final = play(identity, w)
            assert final[24:] == identity[24:]
            key = final[:24]
            if key == identity[:24]:
                continue
            prev = best.get(key)
            if prev is None or (len(w), w) < (len(prev[0]), prev[0]):
                best[key] = (w, p, i, c)
    return loops, best, tested, eligible


def compare_masks(loops, universal):
    # Local loops move centers within one triple. A nontrivial 3-cycle
    # preserves its colors exactly when all three colors agree.
    local = []
    for w in loops:
        p = play(identity, w)
        assert p[24:36] == identity[24:36]
        faces = {i // 3 for i in range(36, 60) if p[i] != i}
        assert len(faces) == 1
        local.append((w, 1 << (next(iter(faces)) - 12)))
    candidates = [(identity[:24], 0)]
    for w, _ in local:
        candidates.append((play(identity, w)[:24], 0))
    # Compute required face masks from the final permutation, allowing
    # cancellation of two local loops on the same face.
    pairs = [((), identity)]
    for a, _ in local:
        pairs.append((a, play(identity, a)))
        for b, _ in local:
            pairs.append((a + b, play(identity, a + b)))
    requirements = []
    for w, p in pairs:
        mask = 0
        for i in range(36, 60, 3):
            triple = p[i:i+3]
            assert sorted(triple) == list(range(i, i+3))
            if triple != identity[i:i+3]:
                assert all(triple[j] != i+j for j in range(3))
                mask |= 1 << ((i-36)//3)
        requirements.append((p[:24], mask))
    histogram = Counter()
    for mask in range(256):
        old = {p for p, needed in requirements if needed & mask == needed}
        new = set(universal) - old
        histogram[(len(old), len(new))] += 1
    return histogram


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--compare', type=Path)
    ap.add_argument('--depth', type=int, default=4, choices=range(5))
    args = ap.parse_args()
    loops, best, tested, eligible = build(args.depth)
    # Check each word on the independent physical model too.
    for key, (w, _, _, _) in best.items():
        s = play(solved, w)
        assert s[:24] == bytes(solved[j] for j in key)
        assert s[24:] == solved[24:]
        check(s, undo(w))
    if args.compare:
        external = json.loads(args.compare.read_text())
        other = {bytes.fromhex(r.get('corner_action', r.get('action'))): word(r['word']) for r in external['witnesses']}
        assert set(other) == set(best)
        for key, w in other.items():
            assert play(identity, w)[:24] == key
            assert play(identity, w)[24:] == identity[24:]
            assert len(w) == len(best[key][0])
    hist = compare_masks(loops, best)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / 'words.tsv').open('w') as f:
        for key, (w, p, i, c) in sorted(best.items()):
            f.write(f'{key.hex()}\t{fmt(w)}\t{fmt(p)}\t{i}\t{fmt(c)}\n')
    report = dict(tested=tested, eligible=eligible, distinct=len(best),
                  length_histogram=dict(sorted(Counter(len(v[0]) for v in best.values()).items())),
                  mono_mask_histogram=[dict(local=k[0], additional=k[1], masks=v)
                                       for k, v in sorted(hist.items())],
                  scope='At a fixed body and starting corner action, local words of up to two nine-turn loops versus the supplied universal corrections. Masks specify monochromatic center faces. Other full-puzzle words are not excluded.')
    (args.output / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k:v for k,v in report.items() if k != 'mono_mask_histogram'}))

if __name__ == '__main__':
    main()
