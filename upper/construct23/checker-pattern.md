# Physical checkerboard patterns

`CheckerPattern.lean` checks the actual 12 edge and 12 B-centre sites.
`key_run_iff` shows that equality of this projection is preserved and
reflected by any common suffix. `cross_key` compares different suffixes by
transporting one offer back into the other frame. Different resulting keys
exclude full-state overlap. This applies to fixed-frame fan accounting.

`b_word` checks the action of B-only words on the four centre triples.
`b_edge_word` checks the same four rotations on the twelve edge sites.
Consequently a zero-offset B word fixes both the edges and B centres.
`offset_encode` constructs every four-trit pattern, and `pattern_iff`
identifies equality of labelled B-site actions with equality of offsets.
`b_pattern_core` permits a preceding correction that fixes the B pattern.
The hypotheses must be checked on the actual source state. In particular,
these results do not assert that an arbitrary word fixes the B pattern,
or that four trits distinguish states with repeated colours.

Run from `lean/` with `lake env lean -j1 ../upper/construct23/CheckerPattern.lean`.
The numerical fan census, core fixing, edge/corner separation and symmetry
weights remain separate obligations.

`commutator_fixes_centres` and `conjugate_fixes_centres` certify a
constructive supply of B-centre-fixing words. Their costs are the literal
word lengths, proved by `commutator_length` and `conjugate_length`.
Run `python3 -B upper/construct23/checker_commutators.py --output /tmp/checker-commutators`
from the repository root. The native audit finds 48 new labelled-site
actions among the 512 six-turn conjugates, relative to all B-only
zero-offset words through five turns. Each also has a distinct new
corner/edge projection. Their minimum B-only labelled-permutation cost is
six turns. The retained words are in `checker-commutators/new.tsv`.
All 48 core projections already have five-turn B-only spellings with
nonzero trit offsets. `core-short.tsv` records these spellings and their
full physical permutations. The six-turn words realize zero offset,
which the five-turn projected spellings do not. The audit does
not compare against unrestricted A/B words.
This is a local core-bank extension, not a count of new globally covered
positions. Compare against the existing 11,520-action core and its cost
table before assigning any global coverage credit.
