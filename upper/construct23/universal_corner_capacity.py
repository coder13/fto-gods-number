"""Inspect the literal bank used by UniversalCorners.lean without changing it."""
import ast
import collections
import hashlib
import json
from pathlib import Path

source = Path(__file__).with_name("UniversalCorners.lean").read_bytes()
text = source.decode()
literal = text.split("def words : List (List Move) := ", 1)[1].split("\nset_option", 1)[0].strip()
words = ast.literal_eval(literal)
assert all(isinstance(w, list) and all(type(m) is int and 0 <= m < 16 for m in w)
           for w in words)
hist = collections.Counter(map(len, words))
assert len(words) == 725 and len({tuple(w) for w in words}) == 725
assert [] in words and all(not w or len(w) >= 12 for w in words)
print(json.dumps({
    "source_sha256": hashlib.sha256(source).hexdigest(),
    "entries": len(words),
    "length_histogram": dict(sorted(hist.items())),
    "maximum_literal_entries_after_concatenation_cost_23": len(words),
    "required_distinct_corner_actions": 11520,
    "scope": "literal concatenations of this bank only; no inserted moves or seam reductions"
}, indent=2))
