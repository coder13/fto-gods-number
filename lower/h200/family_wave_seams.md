# Why retain more than one solution per corner?

Two solutions of equal length can begin with different turns. When a
short route takes a neighbouring body to the solved body, one beginning
may cancel the last setup turn and make the difference between 21 and
20. This is a positive search. A missing answer does not exclude a
shorter solution.

The [frozen pilot](results/global-return-pilot.tsv) and its
[extra solution](results/global-return-extra.tsv) left 212 requests
through 20. The [grouping](results/global-return-shared.json) projects
these to 19 requests through 19 at a one-turn body or seven symmetry
classes at the solved body. For those seven classes, a 10+10 search
retained 2,186 collision records. It keeps one predecessor per endpoint,
so it can still miss useful paths. Expanding the recovered solutions
under all 48 symmetries gave 97,728 distinct (state, solution) pairs.

| Same route enumeration and reductions | One-turn requests | Two-turn requests |
|---|---:|---:|
| Shortest recovered solution per exact state, ties lexicographic | 0/19 | 4/212 |
| All recovered alternatives | 18/19 | 202/212 |

All ten remaining requests share parent 6558 in the sorted corner table.
The four families with trivial stabilizer still lack 3, 2, 2 and 3 rows
through 20. Both stabilizer-six families passed all 11,520 rows. The
[checker](family_wave_seams_check.py) rebuilds their ledgers from the
earlier one-turn ledger and pilot plus the [supplement](results/family-wave/seams2.tsv).
It verifies all completed rows in both native and physical models.
The [parent results](results/family-wave/seams1.tsv) are checked separately.

Lean checks each full ledger and proves every legal state within three
setup turns of a symmetric copy can be solved within 23. The sizes of
the two canonical neighbourhoods are 454 each. Their union has size 790.
Of these, 118 were in the [prior list](results/global-return-completed.tsv).
The [672 additions](results/family-wave/seams-additional.txt) are checked
by native enumeration. This brings that snapshot to 3,213. The count is
specific to this cluster and is not a global throughput estimate.

## Reproduction

From `lower/h200` with the repository toolchain and Lean dependencies built:

```sh
(cd ../../lean && lake build Fto.Lower.GlobalRadius)
export LEAN_PATH="$PWD/../../lean/.lake/build/lib/lean"
python3 -B family_wave_seams_check.py --lean --output ../../data/seams-audit
python3 -B family_wave_seams.py --build ../../data/seams-search
for i in 1 2; do cmp ../../data/seams-search/answers$i.tsv results/family-wave/seams$i.tsv; done
```

Use new directories. The first check can omit both flags for native-only
replay. Each Lean source is separate and uses the same theorem name.
The optional search took 65.0 seconds on three Mac CPU threads, followed
by 5.65 seconds for recovery and comparison. Compilation and model
serialization are excluded. Audit including Lean took 16.4 seconds.

| Anchor prefix | SHA-256 of the uncompressed reconstructed ledger |
|---|---|
| 181a221b1f1d | `f1578e27c3d131d19aef134cd66ad8b810f2eae4a7027b1762595fd030da462d` |
| 181a221b211d | `7982528a9482901cb5269f325cb4feacb6561e019ff9a97c759193b0cfb44cf0` |
