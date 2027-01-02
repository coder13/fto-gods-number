"""Replay the retained physical head table without rerunning the search."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
from corner_prefix_supply import A, B, solved, play, packed, score, archived_scores

HERE = Path(__file__).resolve().parent
table = HERE / 'corner_interleaved_heads.tsv'
denied = archived_scores()
for n in range(5):
    for word in product(range(16), repeat=n):
        denied.add(packed(score(play(solved, word))))

previous = -1
lengths = Counter()
for line in table.read_text().splitlines():
    value, word = line.split()
    value = int(value)
    word = tuple(int(m, 16) for m in word)
    assert value > previous and value not in denied
    assert 3 <= len(word) <= 7
    assert all(m in A for m in word[:-3])
    assert word[-3] in B and word[-2] in A and word[-1] in B
    assert packed(score(play(solved, word))) == value
    previous = value
    lengths[len(word)] += 1

print(json.dumps({'table_sha256': sha256(table.read_bytes()).hexdigest(),
                  'distinct_replayed_scores': sum(lengths.values()),
                  'head_lengths': dict(sorted(lengths.items())),
                  'fixed_frame_A_tail_states': sum(lengths.values()) * 933120,
                  'scope': 'native physical replay, not a kernel count'}, indent=2))
