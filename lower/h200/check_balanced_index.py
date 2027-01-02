"""Exhaustive native controls for the balanced-colour rank specification.

Lean proves the abstract catalogue is strictly lexicographically increasing,
complete, and has 369600 elements. Here the native routines are checked
against those characterising properties for every index.
"""
from collections import Counter
from global_checker_target_shards import N, unrank
from global_checker_body_union import colour_rank

def main():
    previous = None
    for i in range(N):
        w = unrank(i)
        if len(w) != 12 or Counter(w) != {0: 3, 1: 3, 2: 3, 3: 3}:
            raise ValueError(f"unbalanced at {i}")
        if previous is not None and not previous < w:
            raise ValueError(f"not strictly increasing at {i}")
        if colour_rank(w, list(range(4))) != i:
            raise ValueError(f"round trip at {i}")
        previous = w
    print(f"{N} balanced, strictly increasing, round trips passed")

if __name__ == "__main__":
    main()
