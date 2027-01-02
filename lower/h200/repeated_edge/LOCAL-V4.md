# Inverse-scramble inventory

This is a bounded CPU experiment. It does not certify the global diameter.

For a supplied solution scramble, first transport its endpoint to the fixed solved frame. Reverse the transported scramble to construct a legal position from solved. The forward scramble solves that position. Canonicalize with the 576 physical symmetry/colour actions and replay in both puzzle models. This construction depends on the supplied scramble. It does not define inversion on coloured positions.

The 48 frozen repeated-edge pairs contain 502,263 source rows and 502,236 distinct canonical positions. Their transported inverses produce 502,263 distinct canonical positions. None overlap the original inventory. Of these, 24,937 occur in the supplied historical priors, leaving 477,326 new classes relative to those inputs. Each has stabilizer 1, for a raw orbit mass of 274,939,776. This is scoped novelty only. Other historical certificates and the full global census were not checked. A new position does not imply a completed family.

The 65.78 s measurement includes source replay, inversion, deduplication, dual-model replay and export. It excludes the cost of discovering the source solutions and is a CPU measurement. The independent verifier reconstructs every source inverse and checks every exported witness and its provenance. The Lean theorem in `lean/Fto/Lower/InverseScramble.lean` establishes the general fixed-frame inverse certificate. The exported rows have not been individually linked to Lean.

The full census contains approximately 6.5434e20 symmetry classes. Even granting a perfect yield of one previously unseen class per operation, 720 A40-hours would require about 2.52e14 classes per second. This experiment supplies no such throughput or globally uniform coverage guarantee. Repeating inversion of the same normalized scramble returns the original position. A broader symbolic covering construction or another major reduction remains necessary.

## Evidence and reproduction

The frozen results are in `lower/h200/results/family-wave/inverse-inventory-v3/`. `inputs-sha256.json` identifies the exact inputs and output. The compressed witness rows contain canonical position, solution scramble, zero-based pair, zero-based data row, and stabilizer size. The report's output hash covers uncompressed rows. The small pilot files are also priors for the full run.

From the repository root, with fresh output directories:

```sh
D=lower/h200/results
O=$D/family-wave/inverse-inventory-v3
P=lower/h200/repeated_edge
python3 -B "$P/quotient_audit.py" "$D/family-wave/repeated-edge-trial-v2/evidence.tar.gz" "$D/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz" /tmp/fto-quotient-new
python3 -B "$P/inverse_audit.py" "$D/family-wave/repeated-edge-trial-v2/evidence.tar.gz" /tmp/fto-quotient-new /tmp/fto-inverse-new
python3 -B "$P/inverse_inventory.py" "$D/family-wave/repeated-edge-v1" "$D/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz" /tmp/fto-inventory-new \\
  --prior "$D/family-wave/scramble-orbit-v1/witnesses.tsv.gz" \\
  --prior "$D/family-wave/scramble-extend-v1/witnesses.tsv.gz" \\
  --prior "$D/global-checker-target-ownership-v1/body6576-extension-slack/targets.tsv.gz" \\
  --prior "$O/pilot-quotient/witnesses.tsv.gz" --prior "$O/pilot-inverse/witnesses.tsv.gz"
python3 -B "$P/inverse_inventory_verify.py" "$D/family-wave/repeated-edge-v1" "$D/global-checker-target-ownership-v1/body6576-projected/union.tsv.gz" /tmp/fto-inventory-new \\
  --prior "$D/family-wave/scramble-orbit-v1/witnesses.tsv.gz" \\
  --prior "$D/family-wave/scramble-extend-v1/witnesses.tsv.gz" \\
  --prior "$D/global-checker-target-ownership-v1/body6576-extension-slack/targets.tsv.gz" \\
  --prior "$O/pilot-quotient/witnesses.tsv.gz" --prior "$O/pilot-inverse/witnesses.tsv.gz"
```

Compare the uncompressed output hash with `report.json`. The independent verifier checks disjointness from the supplied prior inventory and original sources. Timing varies by machine.

## Target-directed controls

The included compressed demand queue has uncompressed SHA256
`b5d1e6acd40160179ec1ff382c630c142fa6a691107f181721667fc2c1dfab93`,
matching the previously frozen demand index. None of the 477,326 inverse
classes intersects its 5,206 classes. A positive symmetry-transport control
passed. This is a historical queue and is not a global census.

A direct one-turn join against the original and inverse banks tested all
16 moves and the direct position for each queue entry. The banks contained
979,562 distinct classes, 859,973 with a solution of at most 22 moves.
Three constructed positive controls passed dual replay. There were zero
verified queue hits in 5.20 s including 4.44 s setup. A separate deterministic
pilot of cyclic shifts in both directions on 1,152 source scrambles tested
46,928 shifts and found zero queue hits. Neither result rules out other
solutions or longer joins.

```sh
D=lower/h200/results
O=$D/family-wave/inverse-inventory-v3
P=lower/h200/repeated_edge
python3 -B "$P/inverse_target_overlap.py" "$O/demand-queue.tsv.gz" "$O/witnesses.tsv.gz" /tmp/fto-overlap-new --demand-queue
python3 -B "$P/neighbor_target_join.py" "$D/family-wave/repeated-edge-v1" "$O/witnesses.tsv.gz" "$O/demand-queue.tsv.gz" /tmp/fto-neighbor-new
python3 -B "$P/cyclic_target_pilot.py" "$D/family-wave/repeated-edge-v1" "$O/demand-queue.tsv.gz" /tmp/fto-cyclic-new
```
