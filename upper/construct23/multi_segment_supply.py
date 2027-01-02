"""Bounded physical pilot: A-prefix / B² / A / B / A-tail.

A-prefix: one actual lift per projected corner action at length <=8.
The B² choice is eight declared adjacent-generator pairs. All eight
intervening A and final B moves are tried. No global novelty is inferred.
"""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

from corner_prefix_supply import (HERE, SHIFT, B, A, corner_words, solved, play,
                                  moves, TRIPLES, packed, score, archived_scores)


def main():
    denied = archived_scores()
    for n in range(5):
        for w in product(range(16), repeat=n):
            denied.add(packed(score(play(solved, w))))
    prefixes = [(play(solved,u),u) for u in corner_words().values() if len(u) <= 8]
    pairs = tuple((B[i], B[(i+1) % len(B)]) for i in range(len(B)))
    sites = tuple(i for triple in TRIPLES for i in triple)
    weights = tuple(256**(i//3) for i in range(24))
    # Exclude the complete prior A≤4/B/A/B score family, not only the
    # representative table. This is 4,681 physical A words × 512 middles.
    short_prefixes = [play(solved,u) for n in range(5) for u in product(SHIFT,repeat=n)]
    for b0,a,b1 in product(B, SHIFT, B):
        src = tuple(moves[b0][moves[a][moves[b1][i]]] for i in sites)
        denied.update(sum(s[i]*w for i,w in zip(src,weights)) for s in short_prefixes)
    best = {}
    for (b0,b1),a,b2 in product(pairs, SHIFT, B):
        mid = (b0,b1,a,b2)
        src = sites
        for m in reversed(mid):
            src = tuple(moves[m][i] for i in src)
        for s,u in prefixes:
            sc = sum(s[i]*w for i,w in zip(src,weights))
            if sc in denied:
                continue
            prev = best.get(sc)
            if prev is None or len(u) < len(prev[0]):
                best[sc] = (u,mid)
    assert all(len(u) <= 4 and packed(score(play(solved,u+mid))) == sc
               for sc,(u,mid) in best.items())
    table = HERE / 'multi_segment_heads.tsv'
    with table.open('w') as f:
        for sc,(u,mid) in sorted(best.items()):
            f.write(f'{sc}\t' + ''.join(format(m,'x') for m in u+mid) + '\n')
    lengths = Counter(len(u)+len(mid) for u,mid in best.values())
    print(json.dumps({
        'scope': 'one physical lift per A corner action through 8, eight B² pairs, A, B, then full A tail',
        'prefix_lifts': len(prefixes), 'middle_words': len(pairs)*len(SHIFT)*len(B),
        'raw_heads': len(prefixes)*len(pairs)*len(SHIFT)*len(B),
        'excluded': 'all <=4-turn scores, named 647 archive, all A<=4/B/A/B scores',
        'new_distinct_scores': len(best), 'head_lengths': dict(sorted(lengths.items())),
        'tail_price': 11, 'max_total_cost': max(lengths)+11 if lengths else None,
        'fixed_frame_states': len(best)*933120,
        'table_sha256': sha256(table.read_bytes()).hexdigest(),
        'scope_warning': 'native fixed-frame score census only; other longer banks and symmetries not reconciled'
    }, indent=2))


if __name__ == '__main__':
    main()
