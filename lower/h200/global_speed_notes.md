# Shared search CPU experiments

These experiments leave the pinned worker unchanged. They use the shared
palette generator and the existing native model. They are CPU prototypes.
No CUDA execution or production depth-23 timing was performed.

## Edge gate

The indexed edge orbit is invariant under the symmetry used by the
shared key and under centre renaming. The suffix builder marks each
orbit reachable at each radius, including the root and first turn.
A forward node whose orbit is absent can skip the centre key and Bloom
probe. Every represented suffix still passes this extra test. Bloom
collisions may cause the baseline to visit extra nodes, so expanded
counts need not agree in general. The comparison checks every raw hit,
including multiplicities, and the reported control streams matched
byte for byte.

On Bespin at depth 11, radius 6, one template, 30 timed passes, the
baseline search took approximately 0.17 seconds per pass and the gate
approximately 0.032 seconds. Setup took approximately 20 seconds per
variant, dominated by the edge index. The 8,520 emitted hits and the
entire output stream matched. The result is specific to this shallow
control and CPU. The gate needs a populated edge index. Its present
byte writes are single-threaded. A CUDA version needs race-safe word
updates or a separately constructed mask and further testing.

## Interleaving

The CPU driver shares a single suffix table among up to 16 roots.
An unused high path nibble identifies the template, with depth at most
23. It interleaves the normal frontier through the existing batch
visitor. It compares tagged hit multisets and aggregate level counts
against serial scans, for both the original and edge-gated keys.

The [Bespin results](global_speed_multi_results.json) cover 16 distinct
edge orbits generated from deterministic scrambles at depth 11, radius
6, with three alternating trials. Each pass emitted 4,190 hits with
identical tagged multisets. Every unique tagged hit was independently
replayed in both models against its own template via `slot_for_hit`.
Expansion counts match between modes for each filter. The edge gate
can remove false-positive branches, so counts can differ across filters.

Baseline serial took 1.65–2.24 seconds and mixed took 1.69–2.33 seconds.
With the gate, serial took 0.730–0.926 seconds and mixed took
0.662–0.968 seconds. These CPU measurements show no clear interleaving
benefit. The existing worker already reuses suffix tables across sequential
bodies. A GPU implementation would need to propagate template IDs
through every frontier and receipt, preserve shard boundaries and
verify each template's recovered start independently. More occupancy
is possible but has not been measured.

## Reproduction

Run from the repository root on a CPU host with Python 3 and C++17.
The scripts cap child address space at 6 GiB and run searches serially.
Use an existing scratch directory. Compilation and setup are included
in wall time where reported.

```sh
mkdir -p data/global/speed
python3 -B lower/h200/global_speed_bench.py data/global/speed
python3 -B lower/h200/global_speed_bench.py data/global/speed --depth 13 --radius 6 --repeat 1
python3 -B lower/h200/global_speed_multi.py data/global/speed
```

## Deeper comparison and edge distances

At depth 13 and radius 6, one pass produced 10,405 identical raw hits
with multiplicities. Search took 24.70 seconds baseline and 6.06 seconds
with the gate. Setup was 20.22 and 14.15 seconds respectively and varied
between runs. The gate changed the number of nodes at level 5 from
15,200 to 15,191. This removes false-positive Bloom branches. Output
ordering can consequently change. The benchmark compares hit multisets.
See [deep results](global_speed_deep_results.json).

An edge-only BFS enumerated the quotient under the same symmetry group.
Each class was weighted by its orbit size. The solved frame orbit has
12 rows. The maximum distance from this orbit is 11, which is not an
all-pairs graph diameter. The traversal checked the inverse of each
move and accounted for all 239,500,800 even edge rows in 416,888 classes.

| Radius | Rows outside radius | Fraction of all edge rows |
|---:|---:|---:|
| 8 | 52,014,768 | 21.7179934% |
| 9 | 247,212 | 0.1032197% |
| 10 | 288 | 0.0001202501% |
| 11 | 0 | 0% |

See [edge distances](global_speed_edges_results.json). These fractions
are uniform over edge rows, and do not measure the distribution of
forward frontier nodes. At radius 11 the gate cannot reject any legal
edge row. The shallow speedup therefore provides no evidence of a
production-radius gain.

```sh
python3 -B lower/h200/global_speed_edges.py data/global/speed
```
