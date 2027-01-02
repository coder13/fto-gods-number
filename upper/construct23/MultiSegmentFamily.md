# Charged multi-segment families

The physical schedule is A-prefix / B / B / A / B / A-tail. Each
prefix is a real A word, including its trits. Each middle move is charged.
The last A action has an independently certified price. With prefix length
at most eight and tail price at most eleven, the total is at most 23.

`MultiSegmentFamily.lean` proves the physical bound, injectivity after
selection by the eight conserved A-triple sums, and separation from
`CornerInterleaved`. Its finite-panel interface takes actual seeds and a
score-injectivity proof. `no_four_prefix` rules out whole-slice supply
for prefixes through four turns even with all B/B/A/B middles and
independently chosen complete A keys at each body. The raw head count is
19,173,376, below the necessary 94,864,000. It does not rule out other
schedules, frames, or multi-tail constructions.

The native pilot selects one physical lift per A corner action through
eight turns, eight specified B-pairs, all intervening A and B moves, and
a full A tail. The replayed table has 28,786 distinct scores. All retained
heads actually cost at most eight turns, so their states cost at most 19.
The 26,860,792,320 fixed-frame states exclude all scores of four-turn
words, the named 647-score archive and all A≤4/B/A/B heads. This count
uses the kernel-proved injectivity of the full 933,120-element A tail.
The count and table replay are native checks. Twelve physical samples
also pass Lean kernel replay in `MultiSegmentControl.lean`. The full
numeric table has not been kernel-certified, and other longer families
and symmetry overlaps have not been reconciled. No whole-slice or global
claim follows.

`CornerInterleaved` is the preceding A≤4/B/A/B family. Its native
pilot retained 12,651 scores, or 11,804,901,120 fixed-frame states at
cost ≤18, against the four-turn and named archives. The additional
`no_five_prefix` veto allows all A-prefix words through five for this
schedule. The retained multi-segment table is disjoint from that entire
preceding family by its score exclusion.

`PricedTailMeet.lean` proves exact recognition for an arbitrary board
schedule ending in A. It filters generated prefixes by the conserved score,
then requires a full physical A-key match within the remaining budget.
Score equality alone is insufficient. It makes no assertion that every
legal state has such a match.

## Reproduction

From the repository root, run

```sh
python3 upper/construct23/corner_prefix_supply.py > upper/construct23/corner_prefix_supply.json
python3 upper/construct23/audit_corner_interleaved.py > upper/construct23/corner_interleaved_audit.json
python3 upper/construct23/multi_segment_supply.py > upper/construct23/multi_segment_supply.json
python3 upper/construct23/audit_multi_segment.py > upper/construct23/multi_segment_audit.json
```

Compile `CornerInterleaved`, `CornerInterleavedControl`,
`MultiSegmentFamily`, `MultiSegmentControl`, and `PricedTailMeet`
in that order using Lean 4.37.1, `-j1`, the existing project
`.olean` dependencies, and the directory containing the newly
compiled `.olean` files on `LEAN_PATH`. The printed axioms are limited
to the standard Lean axioms shown by each file.

## Target-owned recognition

`PhysicalTailMatcher.match_iff` proves that the labelled tip and ring
conditions are equivalent to full physical equality after a specified A
key. `mismatch` rejects an A-only continuation on a conserved-score
mismatch. `priced_hit` turns a positive shell bit and the physical
conditions into an explicit A word of the charged length.

`physical_tail_match.py` recovers the unique candidate tip permutation
from legal source tip pairs, checks every remaining tip and ring site,
and retains all compatible trit offsets. It uses the existing shell
predecessor data to reconstruct a word, then replays it. Its positive
outputs are checked physically. A negative native lookup is not a Lean
nonreachability proof. The controls include 32 positive replays, 32
score mismatches and 1,880 comparisons with exhaustive radius 0–2 words.

`target_owned_heads.py` and `target_owned_heads.cpp` search all
4,681 raw A-prefix words through length four and all 4,096 B/B/A/B
middles. The final A action is recovered against each target and
charged at most eleven, for a total at most 19. This is a bounded
fixed-frame search, with no symmetry transport. On the authorized
development file with SHA-256
`e2c8da6693052b35bf79474a1d2e4a98e2797731ab25fea475cafa6d558af984`,
the native join found 0 of 3,259 targets and recovered all 32 planted
controls. This is a negative calibration for this schedule and frame,
not an exclusion of unrestricted solutions or a kernel proof of the
negative results. The saved `development_multi_audit.json` records the
scope and runtime. No holdout was read.

To reproduce the native checks from the repository root, run

```sh
python3 upper/construct23/physical_tail_match.py
python3 upper/construct23/target_owned_heads.py \
  --targets /path/to/development.tsv --witnesses /tmp/witnesses.tsv
```

The second command requires a C++17 compiler. Supply the same
development file to reproduce the recorded panel. Compile
`PhysicalTailMatcher.lean` after `PricedTailMeet.lean` with the same
Lean settings as above.
