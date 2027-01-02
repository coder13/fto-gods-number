"""Count distinct physical permutations from exactly two moves."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from model import moves
pairs = {bytes(moves[a][moves[b][i]] for i in range(60))
         for a in range(16) for b in range(16)}
print(json.dumps(dict(ordered_pairs=256, distinct_full_site_actions=len(pairs))))
assert len(pairs) == 225
