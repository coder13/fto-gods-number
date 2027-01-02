# Edge orbits in the benchmark slice

The benchmark fixes Python `S[0]` (native benchmark side 1), palette
`27282a272b282a272b2a2b28`, and one edge arrangement, then varies every opposite
palette and corner arrangement. Under the project's 576 paired symmetries, the
subgroup preserving this named palette and its side has order **1**. There is no
within-slice edge transfer from these symmetries.

The entire named slice has 239,500,800 even edge permutations under the
census. Burnside's lemma gives **239,500,800** edge-bucket orbits under this
palette stabilizer. The opposite palette in the same body has stabilizer 24
and 9,983,412 edge-bucket orbits. Those figures apply only when that opposite
palette is held fixed. The earlier version of this audit incorrectly treated
it as the benchmark's named palette.

This counts bucket orbits, not solved states or a completion time. The
benchmark's depth-7 result remains scoped to its single edge and named
palette. Paired images can reach other named slices.

For each paired symmetry, the fixed-edge equation is `x = c x p` for an
even permutation x. The script counts even conjugators from the cycle types
of p and the inverse of c. If the centralizer contains an odd permutation,
half the conjugators are even. Otherwise a single conjugator determines the
parity of all of them. Exhaustive four-site controls check this formula.

From the repository root run

```sh
python3 lower/h200/center-fibers-audit/benchmark_edge_orbits.py > /tmp/benchmark-edge-orbits.json
```

Compare with `benchmark-edge-orbits.json`. The frozen body is from the CPU benchmark's `batch-edge/body.hex`.
