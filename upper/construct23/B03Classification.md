# B03 physical classification and priced supply

The serial Lean checks in `B03Classification.lean` and
`B03SupplyOutside.lean` establish the physical radius-two classification
and 80 distinct selected targets with a charged ≤21 solution outside
the B03 orbit. The 80 are transported from five supplied 21-move
words. Each has a ≤2-move prefix from the named root, a physical
symmetry to a literal selected slice, and a full-state equality to a
transported solved representative. The 80 target states are distinct
before selection-frame transport. No distinctness of the transported
states is asserted here.

The radius-two certificate has 273 spellings, 265 safe spellings and
8 bypass spellings. There are 225 distinct native site permutations;
the native report's 219/6 split refers to those permutations.
The five-site B03 fingerprint proves nonmembership in the entire
physical B03 orbit. The six bypass states have replayed 23-turn
certificates. The finite classification is kernel checked.
`generate_b03_receipts.py` reconstructs the native candidate receipts
from the review's model and forced/bypass files. The Lean data and
checks are independent of trusting that script.

The global access hypothesis and the ≤21 solution hypothesis for
every selected state outside B03 remain open in `upper_B03_checked`.
The 80 positive solutions do not establish either hypothesis.
Their prices are explicit word lengths, not optimal distances.

Build serially with the existing dependencies from the repository root.

    export LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean"
    LEAN=lean
    for f in B03Predecessors B03ClassData B03Classification B03TargetSupply B03SupplyOutside; do
      "$LEAN" -j1 -o "/private/tmp/fto-check23/$f.olean" "upper/construct23/$f.lean" || break
    done

## Side-changing priced schedules

`B03SegmentSupply.target_schedule` transports the five source words to
each of the 80 selected targets. The physical generator action either
preserves or swaps the two checkerboards, as checked by
`board_generator`. The resulting schedule has 11–13 nonempty alternating
runs and exactly 21 charged moves. The proof preserves both the run
count and the sum of their actual lengths under transport. This is a
constructive certificate for these targets only. It does not prove that
the displayed run decomposition or move length is minimal.

The serial build above also includes `B03SegmentSupply` after
`B03SupplyOutside`. All six files passed the serial kernel build.

## Selected-frame multiplicity

`B03SelectedMultiplicity.selected_range` and
`representatives_distinct` show that the 80 records yield exactly five
distinct selected-frame states. Each occurs 16 times according to
`multiplicity`. The 80 distinct states proved earlier are in the
pre-transport frame. The selected-frame schedule theorem applies to all
80 records but credits five distinct states, each with an 11–13-run,
21-move certificate. This finite family leaves the full selected-slice
supply premise open.

Build `B03SelectedMultiplicity` after `B03SegmentSupply` in the serial
command above.

## Target-owned key gate

`SegmentRecognizer.supplied_keys` recognizes the transported schedules
with 13 alternating slots, one chosen starting side and one goal frame
per target. Each slot may be empty. The key prices share one total budget.
`SegmentRecognizer.upper_from_keys` gives the full sufficient gate.
For every named slice and every canonical legal join outside the B03
orbit, supply a starting side, a goal frame and a priced 13-slot key
route at budget 21. Global access and a legal representative per named
slice are separate premises. No target is assumed covered merely because
the recognizer exists.

`UniversalMultiRun.exact_slice` gives an unrestricted equivalent gate
using up to k A/B pairs at budget k. It is logically complete and
computationally much larger. The 13-slot gate is sufficient only.
Build these modules after the preceding serial build, with existing
`MultiRunMeet`, `ShortRunGenerator` and `NamedSlicePortfolio` dependencies
available in the Lean path.

    for f in UniversalMultiRun SegmentRecognizer; do
      "$LEAN" -j1 -o "/private/tmp/fto-check23/$f.olean" "upper/construct23/$f.lean" || break
    done
