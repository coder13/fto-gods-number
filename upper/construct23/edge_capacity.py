"""Bound serial edge-first suffix capacity by a small edge projection census.

For a reduced word of length <=13 split after min(8, length) moves.
The suffix has length <=5. For fixed prefix and target edge permutation,
the suffix must have one specific edge permutation. Count the largest
multiplicity of any edge permutation among all reduced suffix words.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import moves

EDGE_ID = bytes(range(12))
EDGE_MOVES = [bytes(i - 24 for i in p[24:36]) for p in moves]


def capacity(n):
    return 1 + sum(16 * 14**i for i in range(n))


def census(depth):
    counts = Counter()

    def visit(edge, word, last):
        counts[edge] += 1
        if len(word) == depth:
            return
        for m, perm in enumerate(EDGE_MOVES):
            if last is None or last % 8 != m % 8:
                visit(bytes(edge[i] for i in perm), word + (m,), m)

    visit(EDGE_ID, (), None)
    assert sum(counts.values()) == capacity(depth)
    return counts


def main():
    counts = census(5)
    max_mult = max(counts.values())
    small = census(2)
    small_max = max(small.values())
    # Twelve goal frames are allowed. This deliberately overcounts words.
    upper = 12 * capacity(8) * max_mult
    upper_small = 12 * capacity(11) * small_max
    fiber = 11520 * 369600**2
    assert small_max == 2 and upper_small < fiber and upper < fiber
    print(json.dumps(dict(
        suffix_depth=5, prefix_depth=8, suffix_words=sum(counts.values()),
        distinct_edge_permutations=len(counts), maximum_multiplicity=max_mult,
        multiplicity_histogram=dict(sorted(Counter(counts.values()).items())),
        prefix_word_bound=capacity(8), twelve_frame_suffix_bound=upper,
        lean_checked_split=dict(prefix_depth=11, suffix_depth=2,
            suffix_words=sum(small.values()), distinct_edge_permutations=len(small),
            maximum_multiplicity=small_max, twelve_frame_suffix_bound=upper_small),
        product_model_edge_fiber=fiber,
        scope='Bound on <=13-turn suffixes from a fixed edge frame, conditional on the product-model fiber count. Not a bound on full FTO distance.'
    ), indent=2))


if __name__ == '__main__':
    main()
