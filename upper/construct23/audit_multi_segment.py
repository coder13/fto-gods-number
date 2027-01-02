"""Replay the retained multi-segment heads and check exact prior exclusions."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from corner_prefix_supply import (HERE, A, B, SHIFT, TRIPLES, solved, play, moves,
                                  score, packed, archived_scores)


def main():
    denied = archived_scores()
    for n in range(5):
        for w in product(range(16), repeat=n):
            denied.add(packed(score(play(solved, w))))
    sites = tuple(i for triple in TRIPLES for i in triple)
    weights = tuple(256**(i//3) for i in range(24))
    prefixes = [play(solved, u) for n in range(5) for u in product(SHIFT, repeat=n)]
    for b0, a, b1 in product(B, SHIFT, B):
        src = tuple(moves[b0][moves[a][moves[b1][i]]] for i in sites)
        denied.update(sum(s[i]*w for i,w in zip(src,weights)) for s in prefixes)
    table = HERE / 'multi_segment_heads.tsv'
    prev = -1
    lengths = Counter()
    for line in table.read_text().splitlines():
        v, text = line.split()
        v = int(v)
        word = tuple(int(m,16) for m in text)
        assert v > prev and v not in denied
        assert 4 <= len(word) <= 8 and all(m in A for m in word[:-4])
        assert word[-4] in B and word[-3] in B and word[-2] in A and word[-1] in B
        assert packed(score(play(solved, word))) == v
        prev = v
        lengths[len(word)] += 1
    print(json.dumps({'table_sha256': sha256(table.read_bytes()).hexdigest(),
        'distinct_replayed_scores': sum(lengths.values()),
        'head_lengths': dict(sorted(lengths.items())),
        'fixed_frame_states': sum(lengths.values()) * 933120,
        'excluded': 'named archive, all <=4-turn and all A<=4/B/A/B scores',
        'scope': 'native replay; no symmetry or longer-family overlap claim'}, indent=2))


if __name__ == '__main__':
    main()
