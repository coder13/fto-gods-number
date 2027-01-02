# Full-site overlap recount

The original opposite-centre literal-colour filter missed valid matches.
The checkerboard generators preserve the opposite centre sites as a set,
while permuting their colours. All earlier overlap counts using that
filter are superseded.

[The new native join](family_wave_paired_symmetry_positions_v2.cpp)
normalizes the B corner and edge action, then compares the full resulting
60-site state. A hash and Bloom filter accelerate lookup only. Hash hits
are checked against the full key. The executable plants 1,000 known
positive controls before the scan. The Python audit replays every
reported intersection with both puzzle models.

| Inventory | Classes | Representative old hits | Conditional net positions |
|---|---:|---:|---:|
| Paired | 8 | 34 | 358,316,448 |
| Weighted prefix 3 | 118 | 964 | 5,285,145,408 |
| Weighted prefix 4 increment | 190 | 951 | 8,510,008,752 |
| Multi increment | 112 | 781 | 5,016,415,632 |

The sum is 19,169,886,240 positions modulo free rotations relative to
the packed B symmetry closure. The 2,730 representative hits include no
new A/B cross intersections in these scans. The counts are conditional
on the native block certificates and the partition and symmetry
arguments. The separate frozen 82-family closure requires its own
intersection audit. These figures do not prove global coverage.

[Versioned audits and intersection rows](results/family-wave/weighted-full-key-v2/)
retain the original inputs' hashes. Reproduce the paired case from
`lower/h200` in a fresh scratch directory with

```sh
D=$(mktemp -d)
V=results/family-wave/weighted-full-key-v2
R=results/family-wave/mixed-aligned/receipts.tsv
c++ -O3 -std=c++17 family_wave_paired_symmetry_positions_v2.cpp -o "$D/join"
python3 -B family_wave_weighted_closure_inputs.py "$R" "$V/paired-empty.json" "$V/paired-records.json" "$D/old"
python3 -B family_wave_weighted_closure_inputs.py "$R" "$V/paired-empty.json" "$V/paired-records.json" "$D/cross" --compare-new
"$D/join" "$D/old" "$D/old.tsv"
"$D/join" "$D/cross" "$D/cross.tsv"
cmp "$D/old.tsv" "$V/symmetry-inputs-v2.tsv"
cmp "$D/cross.tsv" "$V/symmetry-new-inputs-v2.tsv"
python3 -B family_wave_weighted_closure_v2.py "$R" "$V/paired-empty.json" "$V/paired-records.json" "$D/old.tsv" "$D/cross.tsv" "$D/audit.json"
```

The other audits use the same exporters with the frozen weighted
inventories and the `--extra` inventory for earlier increments.
The output TSVs contain the exact replayable transport coordinates.
