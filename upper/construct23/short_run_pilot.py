"""Small fixed-frame physical census of short alternating run schedules.

Counts exact labelled endpoints from solved, not symmetry classes or slice hits.
The baseline allows either starting board and at most three nonempty runs.
"""
from itertools import product
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import solved, play, moves  # noqa: E402

A = frozenset((0, 1, 2, 5, 8, 9, 10, 13))
TRIPLES = ((36,37,38), (39,40,41), (42,43,44), (51,52,53),
           (24,26,32), (25,27,35), (28,31,33), (29,30,34))
assert len(moves) == 16


def score(s):
    # Tuple equivalent to the base-256 encoding in VariableCheckerScores8.
    return tuple(sum(s[i] for i in triple) for triple in TRIPLES)


def packed(parts):
    return sum(v * 256**i for i, v in enumerate(parts))


def archived_scores():
    data = (Path(__file__).parent / 'DoubleBScoreData.lean').read_text()
    lists = re.findall(r'def (?:codes|priorCodes) : List Nat := \[([^\n]*)\]', data)
    assert len(lists) == 2
    return {int(n) for xs in lists for n in xs.split(',')}


def runs(w):
    return sum(i == 0 or (m in A) != (w[i-1] in A) for i, m in enumerate(w))


def census():
    baseline, extended = {}, {}
    abab = set()
    for n in range(5):
        for w in product(range(16), repeat=n):
            r = runs(w)
            if r > 4:
                continue
            s = play(solved, w)
            extended.setdefault(s, w)
            if len(w) == 4 and tuple(m in A for m in w) == (True, False, True, False):
                abab.add(score(s))
            if r <= 3:
                baseline.setdefault(s, w)
    rows = []
    for k in range(5):
        a = {s for s, w in baseline.items() if len(w) <= k}
        b = {s for s, w in extended.items() if len(w) <= k}
        rows.append({'budget': k, 'baseline': len(a), 'extended': len(b),
                     'new': len(b-a)})
    extras = sorted((w, s) for s, w in extended.items() if s not in baseline)
    prior_scores = {score(s) for s in baseline}
    fresh_scores = abab - prior_scores
    archive = archived_scores()
    archive_fresh = {s for s in fresh_scores if packed(s) not in archive}
    return {'scope': 'fixed solved frame; at most 4 turns, 3 vs 4 runs; exact full-state dedup',
            'counts': rows, 'abab_score_supply': {
                'baseline_scores': len(prior_scores), 'abab_scores': len(abab),
                'fresh_scores': len(fresh_scores),
                'distinct_A_tail_states': len(fresh_scores) * 11520 * 81,
                'archived_score_overlap': len(fresh_scores) - len(archive_fresh),
                'fresh_vs_archive_scores': len(archive_fresh),
                'distinct_A_tail_states_vs_archive': len(archive_fresh) * 11520 * 81,
                'prefix_price': 4, 'full_A_tail_price': 11,
                'scope': 'one ABAB prefix per score, excluding <=3-run and named 647 archive scores'},
            'first_new': None if not extras else {
                'word': ''.join(format(m, 'x') for m in extras[0][0]),
                'state_hex': extras[0][1].hex()}}


if __name__ == '__main__':
    print(json.dumps(census(), indent=2))
