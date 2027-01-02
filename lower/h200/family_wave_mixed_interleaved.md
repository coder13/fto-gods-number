# Interleaving turns to find mixed-edge matches

**Superseded for source-aligned comparisons.** The original mixed
generator inverted the source token moves. Its own solutions were
replayed successfully, but its inputs differed from the intended panel.
Use the corrected [aligned experiment](family_wave_mixed_aligned.md).

The [edge enumeration](family_wave_mixed_interleave.py) finds eight
B-edge orbits with multiple raw edges among the 64 B-then-A two-turn
scrambles. A-only scrambles through four turns have no such orbit.

The [native sample](family_wave_mixed_sample.cpp) takes 64 evenly spaced
tokens from each of four frozen held-out lists. It removes the final
two scramble turns and tries all 64 A-then-A and 64 B-then-A extensions,
charging the full two turns. Each entry retains its original depth.
The program aligns full physical permutations into B blocks, deduplicates
identical endpoints, and checks the 10/10 and 10/9 rules. It charges no
coverage for pairs with two 14-turn entries.

| Measure | Count |
|---|---:|
| Entries | 32,768 |
| Distinct endpoints | 30,968 |
| Blocks touched | 26,864 |
| Compatible pairs tested | 6,154 |
| Zero-edge pairs | 1 |
| Complete blocks with A-only entries | 1,141 |
| Complete using zero-edge pairs and short single entries | 2,100 |
| Additional blocks with mixed-edge pairs | 1,889 |

Counts refer to this sample, with each aligned block counted once.
A-only and zero-edge counts overlap and must not be added.
The input scrambles and extensions were replayed in both models and
their projections compared. The pair alignment and coverage tests use
the 60-site model. The run took 2.76 seconds on the Mac after compilation,
including table setup. It has no exported 72-sticker solution certificates
or Lean proof of the generated coverage.
The sample does not establish global unique gain, runtime on A40 or
a feasible 720-hour plan. The next useful test is a larger held-out
comparison including generation, both-model verification and overlap.
No GPU rental was started.

## Larger matched sample

The same four lists at 256 evenly spaced tokens each gave 131,072
entries, 123,904 distinct endpoints and 107,502 blocks. The A-only
subset completed 4,337 blocks. The zero-edge rule plus short entries
completed 7,982. Mixed-edge pairs completed another 7,583 distinct
blocks. The two baselines overlap. The [saved receipts · local file](../../docs/research/local-data.tsv#L100)
record the two source tokens, extension indices and full physical
alignment for each added block. The [independent audit](family_wave_mixed_audit.cpp)
replayed all 7,583, checked both input models, exact subgroup membership,
the offset condition and uniqueness of block keys. Its output is
[here](results/family-wave/mixed/audit.log).

Generation, grouping, checks and receipt writing took 14.31 s on the
Mac including setup. The separate audit took 1.14 s. These timings
exclude compilation and preparing the frozen lists. This comparison
uses the A-only and zero-edge rules on identical sampled inputs, and
does not include the full earlier pipeline's conditional centre rules.
The added blocks have not been deduplicated against historical coverage.
The audit verifies the physical alignment and coverage condition in the
60-site group. Exported full 72-sticker solutions and a Lean linkage are
still needed for proof credit.

## Faster alignment

Restricting the corner search to permutations whose first site has
the minimum reachable label reduced the matched run from 14.31 s to
5.37 s. All tied labels must be retained, and the original permutation
index breaks ties. The resulting receipt file was byte-identical.
This is one local timing per version including setup and output.
The separate audit also exercises both solution branches on all 32
radius-ten misses and one additional target per block. It passed in
1.39 s. The full conditional pipeline overlap remains unmeasured.

The audit also exports [B-face alignment scrambles](results/family-wave/mixed/receipts.tsv.paths)
and replays them on both models. These connect the two entries; they
are not explicit solutions for every member of the block.

The strengthened [solve audit](results/family-wave/mixed/solve-audit.log)
also constructed and executed 250,239 full solving scrambles on the
72-sticker model. This includes all 32 radius-ten misses per block
and one further target. All met the 23-turn limit and reached their
specified goal frame. This is a finite probe of the transfer, with the
full-block condition checked separately on the 60-site subgroup.

For an individual target, run the compiled audit with the receipt file,
zero-based row number and a hexadecimal B-only scramble as its final
three arguments, following the model and physical files. The target is
the first entry followed by that B scramble. The program prints a
verified solving scramble and its goal frame. For example, row 0 with
B scramble `347e` returned a 17-turn solution in the local test.
