# A cost-directed six-run join for two regular FTO bodies

The inputs are slice 6 sample 1 and slice 23 sample 1 from the project's
four-run panel. They were selected because both lack a four-run edge
match. Each body fixes the edge permutation and all visible center
colors. Each row below varies all 11,520 legal corner configurations.

| Slice | ≤5 runs | ≤6 runs | ≤6 or a final singleton seventh run | Remaining |
|---|---:|---:|---:|---:|
| 6 | 2,239 | 9,708 | 11,347 | 173 |
| 23 | 2,311 | 9,821 | 11,285 | 235 |

All counts use at most 23 face turns and all 12 goal frames. The final
singleton is measured from solved toward the target. Reversing the
solution puts that singleton first. At a 21-turn budget the first two
columns give 123 → 598 and 89 → 607, respectively. The singleton
extension increases these to 1,295 and 1,117. A run is a sequence of turns
using just one checkerboard half, as defined in the project's
`global_checker_route.py`. Generation and replay use its native move IDs.

## Why the reduction works

For a six-run sequence, choose one of the two initial sides and fix the
frame. Each run is a pair consisting of an edge action (one of 81 trit
settings) and a core (one of 11,520 choices), with its exact subgroup BFS
cost. Identity runs have cost zero, so all shorter sequences are included.
A three-plus-three edge join keeps every matching trit tuple whose
minimum prices fit. There are 54,455 across the two bodies and both orders.
For a fixed tuple each center palette depends on three cores of one side
interspersed with fixed trit permutations from the other side. Both
palettes still have to agree with the same tuple and frame. The six cores
then determine the corner result.

Two inexpensive restrictions suffice.

1. Let the two three-run prices be L and R. If L + R ≤ D, one is at
   most floor(D / 2). Enumerate both sides only that far first. If
   neither has a hit, discard the tuple. Extend either side only through
   D minus the minimum hit on its partner. If the partner has no cheap
   hit, this side never needs extending.
2. For each triple, guess the **first run of maximum price**. Enumerate
   only the other two, at prices p and q. The missing price is at least
   max(p, q), with strict inequality against any earlier run. Its upper
   bound is the remaining budget. When these conflict, skip the entire
   pair of price buckets. For a viable pair, undo known actions after
   the missing core and apply those before it. This leaves one palette
   equation z C = w. If z and w share a representative r, choose
   transporters with r Tz = z and r Tw = w. The complete solution list is
   Tz⁻¹ H Tw for H in the stabilizer of r. Test each recovered core at
   its actual trit-dependent price. Different orbits give no solution.

Every affordable triple has exactly one first maximum. This argument also
works for longer alternating words, with an additional enumerated core
per extra run of that side. Performance for those words remains open.

## Checks and limits

The new join examined 81,293,872 pairs. A second reconstruction always
undoes the last two cores and looks up the first in the injective map
from solved colors, bypassing the transporter code. It examined
5,005,178,747 pairs. Both recovered the same multiset of 61,857 priced
products. They share the edge preflight, subgroup data and half-budget
filter. The local joins took 2.93 and 89.48 seconds respectively, with
different concurrent machine load. The 61.57× reduction in pair tests
is the more reproducible comparison. Preparation took about 12 seconds
and six-run verification about 5 seconds, excluding compilation. The
singleton extension separately took about 43 seconds for preparation,
20 seconds for joining, and 9 seconds for verification.

The code checks both shallow controls against full-state BFS. It matches
the four earlier selected six-run tuple counts and recovers every
five-run witness at equal or lower cost. All 16 Pi two-body sample
targets admit six-run solutions, even where an earlier witness used
more than six runs. Every stored positive word was replayed against
both the native state and geometric sticker models.

On these two bodies, 3,103 corners have explicit seven-run solutions
within 23 turns and lack six-run solutions within that budget, conditional
on completeness of the computational join. For example, slice 23 sample 1
corner 7 has the 21-turn word `ed7d05820ef3740a9034f`. The calculation
does not exclude shorter unrestricted solutions, establish any optimal
distance, or bound the fraction of cases solved globally. The parent review supplies the complete positive Lean certificates after repair. The restricted-search completeness claim is computational.

## Direct repair after the singleton extension

A local two-thread positive-only solver given two seconds per gap
recovered 167 of 173 and 229 of 235 witnesses in 124.51 seconds total.
Both bodies therefore reached 11,514 of 11,520 verified corners in this
experiment. Fifteen new witnesses used seven runs, with the remainder
using eight through fifteen. The twelve timeouts are listed in
`repair-audit.json`. The parent review combines later extensions by exact corner index and closes the twelve remaining rows.

## Files and reproduction

The local input directory defaults to the existing FTO research
repository's `lower/h200` on this Mac. Set `FTO_H200` to that absolute
directory on another machine. Use Python 3.10+ with assertions enabled
and a little-endian C++17 build. Compressed ledgers have one line per
zero-based corner index followed by length and native solution hex, or
a dash for an unknown. SHA-256 values in `six.json` and `extended.json`
refer to uncompressed ledgers.

Run `python3 -B audit.py repair-2000.jsonl` here to check all saved
positive witnesses, including local repair. Run `bash reproduce.sh` to
rebuild the two searches in a fresh `rebuild` subdirectory and compare
against the archived repair receipts. Pass `--cross-check` to additionally
run the slower first-core reconstruction. The two native join timings
in `timings.log` and `check.log` exclude table generation and replay.

The optional `repair.py` uses the existing local `target-cpu` executable
with its existing pruning tables and two threads. It refuses to overwrite
receipts. Run in the freshly built subdirectory with
`python3 -B ../repair.py` for a new 2-second search per gap. Solver
outcomes can vary with machine load. A timeout always remains unknown.
