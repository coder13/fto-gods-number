# Indexed union at join205

The frozen 444-target queue has 205 covered targets and 239 without a
receipt in the named union. Its covered index set exactly equals join205.
Every match includes an explicit transported word, independently replayed
on the original full state in both models. The audited sources and hashes
are in `audit.json`. This is a queue result, separate from the 81
fixed-body holes on row 307. It is not a global coverage count.

Run `python3 upper/construct23/indexed_union.py --out /private/tmp/fto-indexed-union-recheck`
from the repository root. The named round files can grow; compare hashes
before comparing counts. The separate join205 audit records which delta
receipts passed Lean checks.
