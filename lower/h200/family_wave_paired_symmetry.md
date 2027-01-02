> **Superseded overlap counts.** The literal centre-colour prefilter below
> misses valid intersections because opposite-face turns permute centre sites.
> Use [the full-key recount](family_wave_full_key_v2.md) and its versioned
> evidence for overlap accounting. Individual replayed solutions remain valid.

# Paired A/B blocks and symmetry overlap

The frozen mixed-aligned inventory contains 29,988 B blocks. Searching its
59,976 short entries for aligned A continuations gives 16 certificates
representing 8 distinct A blocks. All short entries and connecting actions
were replayed in the 60-site and 72-sticker models. The A tip criterion is
applied in A coordinates.

Each block contains 933,120 states modulo free rotations. Against the original
B inventory the eight A representatives intersect in 4, 2, 2, 2, 6, 2, 2,
and 4 positions respectively. Their total gain is 7,464,936 positions. The
intersection paths are independently replayed and recorded in
`results/family-wave/paired-symmetry/paired-overlap-final.json`.

## Full symmetry closure

All 288 side-exchanging symmetries were tested against the original B
inventory. None of the eight A blocks is equivalent to an existing B block.
Each A representative has 24 distinct side-preserving images. The 8 classes
are distinct, giving 192 A blocks and, by side exchange, 192 B blocks.

The position audit searches all 288 side-preserving images of the original
B inventory and all 12 free rotations. It uses the A-centre colours and
canonical B-edge colours as a filter, then checks the full 60-site action.
The 24 intersections are individually replayed in both models. A control
first transforms every input B block by a nonidentity symmetry and recovers
the same counts. The second run checks the 192 new A blocks against the
symmetry images of the new B blocks and finds no intersections.

Consequently the additional position count relative to the full symmetry
closure of this frozen B inventory is 358,316,928. This follows from
2 × (192 × 933,120 − 576), where 576 is 24 intersections per representative
times 24 images. The A-typed portion of the old closure is disjoint from
the new A blocks by the whole-block equivalence test. The B-typed portion
has the measured 576 intersections with the new A blocks. Side exchange gives
the same count for new B blocks. The two new sides have empty intersection.

This is conditional on the existing block partition and corner criterion.
It does not count overlaps with other project inventories. The new A
certificates have not been linked into the Lean global census. No global
proof credit is claimed.

## Reproduction

Run from `lower/h200` with the frozen mixed-aligned receipts. The scripts
refuse to overwrite an existing input directory.

    D=../../data/family-wave/strip/stream
    R=results/family-wave/mixed-aligned/receipts.tsv
    python3 -B family_wave_mixed_paired.py "$R" "$D/paired-all.tsv" --limit 29988
    python3 -B family_wave_mixed_paired_overlap.py "$R" "$D/paired-all.tsv" "$D/paired-overlap-final.json"
    python3 -B family_wave_paired_symmetry.py "$R" "$D/paired-overlap-final.json" "$D/paired-symmetry.json"
    python3 -B family_wave_paired_symmetry_inputs.py "$R" "$D/paired-overlap-final.json" "$D/symmetry-inputs"
    python3 -B family_wave_paired_symmetry_inputs.py "$R" "$D/paired-overlap-final.json" "$D/symmetry-new-inputs" --new-swapped
    c++ -O3 -std=c++17 family_wave_paired_symmetry_positions.cpp -o "$D/symmetry-positions"
    "$D/symmetry-positions" "$D/symmetry-inputs" "$D/symmetry-hits.tsv"
    "$D/symmetry-positions" "$D/symmetry-new-inputs" "$D/symmetry-new-hits.tsv"
    python3 -B family_wave_paired_symmetry_audit.py "$R" "$D/paired-overlap-final.json" "$D/paired-symmetry.json" "$D/symmetry-hits.tsv" "$D/symmetry-new-hits.tsv" "$D/symmetry-accounting.json"

The first position run took 4.10 seconds and the new-side run 0.23 seconds
on the Mac, excluding input export and Python replay. The overlap run took
28.12 seconds including setup and dual-model replay. Input hashes and
per-position witnesses are in the evidence directory.

## Expanded short-entry join

A further exhaustive join transformed every packed B root by all 288
B-preserving symmetries and 12 free rotations, then matched against the
59,976 original short entries. The native join took 5.87 seconds, testing
17,416,260 palette candidates and finding 360,048 aligned actions. Only 192
had a nonexceptional A tip action. All 192 were replayed in both models
and mapped to the 8 A classes already found, giving zero additional blocks
beyond their symmetry closure. Python audit took 4.08 seconds. Input export
is additional. The join and audit are in `family_wave_paired_expand*` and
the corresponding evidence files are in the paired-symmetry results directory.

## Weighted 13/14 entry test

The 13+10 and 14+9 budgets can be combined when two aligned entries
cover every A action. For an offset `d` from the 13-turn entry to the
14-turn entry, a common miss exists exactly when `d` belongs to
`M10 * inverse(M9)`, where `Mr` is the set of A actions farther than r
from identity. The native A BFS gives 32 and 2,489 misses respectively.
There are 53,604 forbidden offsets among 933,120 actions. A direct
distance-table test on 1,000 seeded offsets checked the orientation.

We generated 14-turn entries by appending each B turn to an existing
short entry. The exhaustive join against all packed roots under the 288
B-preserving symmetries and 12 rotations tested 135,655,932 palette
candidates. All 359,856 aligned actions were forbidden, so there were
zero new blocks. Of these, 359,664 were identity actions. This result
covers only the generated one-turn extensions, leaving independently
generated 14-turn entries open.

Reproduce with `family_wave_weighted_inputs.py`, compile
`family_wave_weighted_join.cpp` with `c++ -O3 -std=c++17`, then pass
the input directory and output TSV to the binary. The
`family_wave_weighted_control.py` script accepts the generated `bad`
file for direct controls. The latest native run took 22.29 seconds wall
time, excluding setup and the direct controls.

## Budget interpretation

The [held-out pipeline](family_wave_pipe.md) produced at least
126,629,346,228,480 distinct full-symmetry position orbits in 21.68 seconds
on a selected panel. Dividing by 933,120 gives 6.259 million equivalent
blocks per second. Applying that rate to the
654,336,112,126,691,174,304 full-symmetry position orbits in
[BODY_CENSUS.md](BODY_CENSUS.md) gives approximately 31,119 A40 hours.
A 720-hour budget would require approximately 270.54 million equivalent
blocks per second, a 43.22-fold improvement.

This is optimistic arithmetic, not a completion forecast. It assumes
every subsequent equivalent block adds new coverage at the selected-panel
rate, excludes extra setup and formal proof integration, and ignores the
possibility of increasingly expensive gaps. The fixed-13 two-entry
architecture also has a separate 1.129% upper bound before symmetry
reduction, so throughput alone cannot make that architecture complete.
Reproduce the arithmetic with `python3 -B family_wave_budget_bound.py`.

## Independent 14-turn suffixes

A successful extension varies the last three turns of each distinct
11-turn prefix in the frozen entry tokens. There are 3,751 prefixes.
The normal-ending enumeration tested 8,122,680 suffixes and found
184 weighted-safe joins. Native search took 3.75 seconds. The dual-model
replay, direct weighted checks, and symmetry deduplication took 39.24
seconds. The 184 joins give 118 new A symmetry classes. Every class has
24 distinct preserving images, giving 2,832 A blocks and 2,832 swapped B
blocks.

Against the full symmetry closure of the previous packed B inventory and
the earlier eight A classes, the new A representatives have 516 position
intersections. Each representative has 24 images, giving 12,384
intersections. All 516 were replayed in both models. The new A and
swapped B inventories have no cross-side intersection. The conditional
increment is therefore 5,285,166,912 positions modulo rotations.
The old overlap pass took 13.81 seconds, and the final audit took 8.73
seconds. Input generation is additional.

The [join evidence](results/family-wave/paired-symmetry/weighted-prefix-hits.tsv)
uses columns root, rotation, prefix index, three final move IDs, A core
index and A trit index. Prefix indices address the zero-based lines of
[the token list](results/family-wave/paired-symmetry/weighted-prefix-tokens.txt).
Decode a token with `global_checker_batch_generate.entry(token, 0)` and
replace its last two moves with the three listed moves. The root and
rotation refer to the first entry in the frozen mixed-aligned receipt.
The [replayed records](results/family-wave/paired-symmetry/weighted-prefix-audit.json)
contain one representative per distinct A block, including the full
14-turn scramble. The overlap file columns are documented by the header
of the native symmetry-position search. No Lean global credit is claimed.

The independent full-family intersection check by Global Search found
zero overlap with the 59-family closure of 28,704 raw bodies. This does
not subtract other historical inventories.

From `lower/h200`, generate inputs with `family_wave_weighted_inputs.py`
and `family_wave_weighted_prefix.py`. Compile the corresponding C++
search, then run `family_wave_weighted_prefix_audit.py` with the token
list, join TSV and prior paired-overlap JSON. The closure input exporter
and `family_wave_weighted_closure_audit.py` reproduce the symmetry
accounting. Use fresh output directories.

## Four-turn suffix expansion

The next pass fixes ten turns and varies four. It allows every first
turn after the fixed prefix and uses the normal move grammar for the
remaining three. This preserves all 118 earlier classes. The search
checked 130,354,752 suffixes in 23.71 seconds, and dual-model replay
checked 672 safe joins in 83.91 seconds. There are 308 classes in total,
190 beyond the previous 118.

The frozen [v1 evidence](results/family-wave/weighted-prefix4-v1/) includes
the exact token list, join rows, 308 representative certificates, the
190-class increment, and the overlap witnesses. Against the old packed B
closure and the 8 and 118 preceding A classes, the increment has
4,560 A and 4,560 swapped B blocks. The 556 representative intersections
give 13,344 A-side overlaps after symmetry. No new A/B intersections were
found. The conditional gain is 8,510,027,712 positions modulo rotations
before subtracting other inventories. The scope string in the closure
JSON mentions the first 8 classes and the packed B inventory. Its
`--extra` argument also includes the 118-class prior batch.

The 308-class result uses `family_wave_weighted_prefix4.py`,
`family_wave_weighted_prefix4.cpp`, and
`family_wave_weighted_prefix4_audit.py`. The increment is generated by
`family_wave_weighted_increment.py`. The closure exporter and audit
accept `--extra weighted-prefix-audit.json` for the 118-class prior.
The independent 59-family overlap check is a separate inventory.
Formal linkage and other historical inventory overlap remain open.

## Multi-entry closure audit

The frozen [multi-entry audit](results/family-wave/weighted-multi-closure-v1/)
combines 19 additional classes from multi3 with 93 from multi4.
The two multi3 classes already present in prefix4 are excluded.
The 112 representatives each have 24 preserving images. They yield
2,688 A blocks and 2,688 swapped B blocks. Against the packed B closure,
the previous eight paired A classes, and all 308 prefix4 classes, the
position search found 460 intersections on representatives. All were
replayed in both models. The new A and B sides have no intersections.
The conditional incremental count is 5,016,431,040 positions modulo
rotations, before other inventories. The accounting JSON scope string
mentions only the first eight; the exporter and audit also used prefix4
as the explicit `--extra` input.

A 256-prefix five-turn suffix pilot is also recorded in the logs. Selecting
prefixes by prior successful joins produced only four new classes against
prefix4, compared with 22 for the disjoint random sample. Selecting on
prior successes overfit the existing inventory. Neither sample establishes
a global rate.
