# Selected-side full-state audit

The input is the frozen 223 selection from `work/month/guard221/ext12-color.json`
in the coordinator workspace. Its SHA-256 is
`2d5b65991afa493ae649a6c415125f12c57c249ff163b02851ef6a5a36bed0dd`.
It has 12 side-partition representatives and 24 named colored slice
representatives. The route cover and its symmetry linkage are separate
obligations. Here a named slice fixes the colors at the 12 sites of one
side and leaves the opposite palette, edges and corners free.

## Obstruction to using Family218 alone

The legal-product inventory gives 369,600 opposite palettes and
2,759,049,216,000 full states per named center pair. Thus one named slice
has 1,019,744,590,233,600,000 states. The frozen native Family218 histogram
has a maximum of 93,312 states per named center pair across its 12 frames.
A paired symmetry sends a named side slice to a named side slice.
For any one symmetry image, at most 369,600 × 93,312 states can lie in
the selected slice. Taking the union over all 576 actions gives at most
19,865,154,355,200 states, or 0.001948052% of one slice. The bound allows
all those states to be useful at cost 21 and ignores overlap, so it is
deliberately generous. It leaves at least 1,019,724,725,079,244,800 states
uncovered by this source in each slice.

This is conditional on the native Family218 histogram and legal-product
census. It rules out that source and its symmetry images alone as a
whole-slice certificate. It does not give a distance lower bound or
exclude a different construction. The histogram and producer log are
frozen alongside the audit. The native enumeration and its completeness
are not kernel checked here.

## Positive states and boundary controls

Fifty existing solving witnesses supplied prefixes through length 21.
Four-turn extensions of the 14 seeds found in the selected slices gave
24,463 distinct named full states across all 24 slice representatives.
Every retained word was independently replayed in the 60-site and
72-sticker models, with maximum length 21. The compressed receipt columns
are slice index, full state hex and solving scramble hex. The uncompressed
SHA-256 is
`1f6577565ce286ee164ca210060df39307206b4764374b5a14f0029cfb71f028`.
These are raw named states. No global novelty or full-slice coverage is
claimed. The expansion took about 2.4 seconds and the independent replay
about 0.9 seconds on this machine, excluding the source searches.

Two selected-slice states are within two turns of control A, after paired
transport. Conditional on the native depth-22 exclusion for A, both need
at least 21 turns. Neither occurs in the witness bank. The bounded
three-second SAT attempt on each timed out. No exclusion follows. The
boundary JSON records the full state, transformed control and connecting
word. A checked 21-turn word would settle each boundary state at 21 under
the same conditional lower bound.

One checked equal-length short identity in the 23-turn control, together
with commuting terminal turns, produced no matching 21-turn prefix.
This restricted rewrite test does not exclude other 21-turn solutions.

### Costed boundary decisions

The two controls are distinct full symmetry classes, both in slice 12.
Each is a transported image of A followed by two turns. A's native
depth-22 exclusion therefore implies a lower bound of 21 for each,
conditional on that exclusion. A 21-turn witness would meet this bound.
Neither control has a verified 21-turn witness here.

The fixed-prefix join tested lengths 11 through 20 of the known A23
scramble, with arbitrary normalized tails within the remaining budget.
The all-frame extension tested all 12 goal frames and reused two reverse
radius-five tables. It visited 6,333,240 forward words in 15.065 s,
with no hits and a planted positive control. A further test included
the 48 symmetries fixing A, with 96 distinct target images, and tested
literal prefixes 16 through 20 with arbitrary tails. It visited
6,333,180 forward words in 11.125 s, with no hits. These are exact
joins within the specified prefix families, conditional on the move
model and normalization. They leave arbitrary other prefixes untested.
The trace-rewrite and SAT tests are also restricted or timed out.

The prepared full decisions are in
`results/global-checker-guard-boundary-cases.tsv`. They use equivalent
transports of the two controls with checked 25-turn input scrambles.
For a solution in the original slice, transport a recovered word back
using the inverse of its recorded control transport and replay it.
The native 10+11 plan has 48 normalized target orientations per case,
216,004,539,696 left and 57,898,346,017 right lifted arrivals per case,
before any repeated bucket reads. This is 273,902,885,713 per case,
versus 115,796,692,034 for the unusually symmetric A22 control.
These counts are not runtime predictions. No full decision was run.
The prior A22 join took 975.744 s on Bespin; its timing cannot be
transferred directly to these less symmetric targets.

The full-slice obstruction above and these two boundary decisions
answer different questions. Even a successful 21-turn result for both
would not certify the slice.

## Reproduction

From `lower/h200` run

```sh
python3 -B global_checker_guard_slice_capacity.py
python3 -B global_checker_guard_slice_seeds.py
python3 -B global_checker_guard_slice_expand.py /tmp/fresh-slice-witnesses.tsv.gz
python3 -B global_checker_guard_slice_verify.py
python3 -B global_checker_guard_boundary.py
python3 -B global_checker_guard_boundary_rewrite.py
python3 -B global_checker_guard_boundary_sat.py --seconds 3
python3 -B global_checker_guard_boundary_join.py
python3 -B global_checker_guard_boundary_frames.py
python3 -B global_checker_guard_boundary_symmetry.py
python3 -B global_checker_guard_boundary_plan.py
```

The verifier reads the saved receipt. To verify a regenerated receipt,
place it at the saved receipt path in a separate checkout. The SAT test
requires Z3 and is positive-only. No GPU or remote work is involved.
