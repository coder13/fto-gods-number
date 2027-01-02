"""Priced physical A-prefix / B / A / B / A-tail pilot.

The A prefix is one concrete shortest projected-corner word per tip action.
It retains its actual trits. All 512 B/A/B middle words are considered.
The final A action costs at most 11. This is fixed-frame coverage only.
"""
from collections import deque, Counter
from itertools import product
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import solved, play, moves  # noqa: E402
from short_run_pilot import A, TRIPLES, packed, score, archived_scores  # noqa: E402

SHIFT = (0, 1, 2, 5, 8, 9, 10, 13)
B = tuple(m for m in range(16) if m not in A)


def corner_words():
    source = (ROOT / 'lean/Fto/Algebra.lean').read_text()
    rows = {int(i): int(v, 16) for i, v in re.findall(
        r'^  \| (\d+) => 0x([0-9a-f]+)', source, re.M)[:16]}
    turns = [tuple((rows[m] >> (4*i)) & 15 for i in range(12)) for m in SHIFT]
    ident = tuple(range(12))
    words = {ident: ()}
    queue = deque([ident])
    while queue:
        p = queue.popleft()
        for m, turn in zip(SHIFT, turns):
            q = tuple(p[j] for j in turn)
            if q not in words:
                words[q] = words[p] + (m,)
                queue.append(q)
    return words


def main():
    words = corner_words()
    assert len(words) == 11520 and max(map(len, words.values())) == 9
    prefixes = [(play(solved, u), u) for u in words.values()]
    # Every stored prefix is an actual word, not a zero-trit lift.
    assert all(all(m in A for m in u) for _, u in prefixes)
    denied = archived_scores()
    for n in range(5):
        for w in product(range(16), repeat=n):
            denied.add(packed(score(play(solved, w))))
    sites = tuple(i for triple in TRIPLES for i in triple)
    weights = tuple(256**(k//3) for k in range(24))
    best = {}
    for mid in product(B, SHIFT, B):
        # Source indices of each scored site after the three real moves.
        m0,m1,m2 = mid
        src = tuple(moves[m0][moves[m1][moves[m2][i]]] for i in sites)
        for s,u in prefixes:
            sc = sum(s[i]*w for i,w in zip(src,weights))
            if sc in denied:
                continue
            old = best.get(sc)
            if old is None or len(u) < len(old[0]):
                best[sc] = (u,mid)
    # Recompute every retained word's physical score independently.
    assert all(len(u) <= 4 and packed(score(play(solved,u+mid))) == sc
               for sc,(u,mid) in best.items())
    out = HERE / 'corner_interleaved_heads.tsv'
    with out.open('w') as f:
        for sc,(u,mid) in sorted(best.items()):
            f.write(f'{sc}\t' + ''.join(format(m,'x') for m in u+mid) + '\n')
    lengths = Counter(len(u)+len(mid) for u,mid in best.values())
    # A second schedule uses a two-turn B middle. Charge the actual
    # projected-corner lift (at most nine), rather than a uniform A charge.
    # Exclude the first schedule's scores before counting new A-tail fibres.
    denied.update(best)
    double = {}
    double_scores = set()
    for mid in product(B, repeat=2):
        m0,m1 = mid
        src = tuple(moves[m0][moves[m1][i]] for i in sites)
        for s,u in prefixes:
            sc = sum(s[i]*w for i,w in zip(src,weights))
            double_scores.add(sc)
            if sc in denied:
                continue
            old = double.get(sc)
            if old is None or len(u) < len(old[0]):
                double[sc] = (u,mid)
    assert all(packed(score(play(solved,u+mid))) == sc
               for sc,(u,mid) in double.items())
    dl = Counter(len(u)+len(mid) for u,mid in double.values())
    print(json.dumps({
        'scope': 'one physical A-prefix lift per 11520 corner actions, then B/A/B, full A tail',
        'prefix_actions': len(prefixes), 'middle_words': len(B)*len(SHIFT)*len(B),
        'raw_heads': len(prefixes)*len(B)*len(SHIFT)*len(B),
        'excluded': 'all <=4-turn physical scores and named 647 archived scores',
        'distinct_selected_scores': len(best),
        'head_length_histogram': dict(sorted(lengths.items())),
        'double_B_extension': {
            'raw_heads': len(prefixes)*len(B)**2,
            'distinct_scores_before_exclusions': len(double_scores),
            'additional_scores': len(double),
            'head_length_histogram': dict(sorted(dl.items())),
            'max_total_cost': max(dl)+11 if dl else None,
            'distinct_fixed_frame_states': len(double)*933120,
            'excluded': 'same exclusions plus all retained interleaved scores'},
        'tail_cost': 11, 'max_total_cost': max(lengths,default=0)+11,
        'distinct_fixed_frame_states': len(best)*933120,
        'scope_warning': 'native count; not compared with all longer banks or symmetries; no whole-slice claim'
    },indent=2))


if __name__ == '__main__':
    main()
