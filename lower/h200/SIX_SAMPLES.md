# Checking order-six candidates on a CPU

The question for each start is whether **any** solution in at most 23 turns
exists. A verified word removes the start from the lower-bound search.
A failed sample leaves it open. All indices here are zero-based entries of
`order_six.targets()`, distinct from the GPU family numbers.

## Reproduce the evidence

Run from the repository root with Python 3 and a C++17 compiler.

```sh
python3 -B lower/h200/six_shared.py --replay lower/h200/results/six-pair-22.paths
python3 -B lower/h200/six_witnesses.py
bash lower/h200/verify_census.sh
```

The first command reconstructs the two 22-turn witnesses. The second
reconstructs 18 distinct 23-turn witnesses, including the route for 34 from
orientation index 3. Both replay on the native puzzle and a separate
72-sticker representation. The last command also regenerates the packed
Lean input for comparison, checks the distinct orbit count and runs Lean.

## Two search strategies

For 31 and 32, `six_shared.py --radius 9 --positive-only --threads 5`
shares one search. The [original partial run](results/six-pair-22.log)
was terminated after both answers replayed. The positive-only mode now
stops scheduling when both candidate paths have been written. A crash,
a partial run or a failed replay provides no negative evidence. See the
[quotient argument](six_supergroup.md) and [shell proof](../../lean/Fto/Lower/SharedShell.lean).
The [extra odd-length theorem](../../lean/Fto/Lower/SharedOdd.lean)
describes how a future depth-23 exclusion could follow from checked
shorter exclusions and a complete translated middle-turn comparison.
The paired starts fail the shorter-exclusion premise.

For the other cases, the ARM64 sampler uses the 576 ordinary actions.
It builds the exact shell at radius nine with 254,942,326 rows and
extends the left side by two turns and the right side by three.
It samples buckets with trivial edge stabilizers. The hash table
stores complete centre and corner keys. Two centre bitmaps filter
probes, and all entries in the matching chain remain eligible.
In the multi-body mode, two spare bits distinguish up to four centre
assignments. The target corner translation is tested on exact centre
matches. The eight-image mode instead retains the original left table
and pulls right-side probes back through each change of coordinates.

All comparisons are provisional. For a pair of paths, let a take x to
a solved frame and let b solve F(x), with F the translation sending
solved to the target. Undo a, then play b, and correct the initial
frame. [SampleJoin](../../lean/Fto/Lower/SampleJoin.lean) proves the
join for actual paths. For another orientation we also rename the turns
back to the supplied start before independent replay. The search graph,
sampling order and path extraction are outside this Lean theorem.

## Trial record

The following are the original requests. The sampler accepts a new
destination directory for each run. The checked evidence is in
[results/six-samples](results/six-samples/). Matching different valid
words in another run is allowed. Replaying the frozen files must match
their recorded words exactly.

```sh
s=lower/h200/six_sample.py
python3 -B "$s" data/lower/try-35 33 34 35 --buckets 8192 --threads 5
python3 -B "$s" data/lower/try-1080 1080 1081 1082 1083 1084 1085 1086 1087 1088 1089 1090 1091 --buckets 1024 --threads 5
python3 -B "$s" data/lower/try-a 33 34 1074 1075 1076 1077 1078 1079 10510 10511 10512 10513 10514 10515 --buckets 1024 --threads 4 --balanced
python3 -B "$s" data/lower/try-lifts 33 34 --lifts --buckets 128 --threads 4
python3 -B "$s" data/lower/try-lifts-b 33 34 --lifts --start 128 --buckets 896 --threads 5
python3 -B "$s" data/lower/try-lifts-c 33 --lifts --start 1024 --buckets 2048 --threads 5
python3 -B "$s" data/lower/try-10486 10486 10487 10488 10489 10490 10491 --lifts --buckets 1024 --threads 3
```

Use `--start` only with the same target list, ordering method and
implementation. The first trial preceded the centre-indexed table.
The two multi-body trials partly overlapped in time, so their timings
are unsuitable for comparing speeds. The balanced score is a scheduling
heuristic, and neither order establishes an exclusion.

## Keeping the other corners

See [the complete ledger and paths](results/six-body33/). Each exact
edge and centre match determines one starting corner row. The C++ worker
inverts the corner translation, claims one hit per stabilizer orbit and
recovers the retained left paths in a single pass per bucket. Python
reconstructs the words, changes frames, and checks the original and
transported starts. Reproduce from the repository root.

~~~sh
python3 -B lower/h200/six_verify_body.py
python3 -B lower/h200/six_collect.py data/lower/new33 --buckets 512 --threads 4 --fold-inverses
d=lower/h200/results/six-body33
python3 -B lower/h200/six_close.py data/lower/new33/words.tsv "$d/fixed.tsv" "$d/cpu.tsv" "$d/deeper.tsv" --ledger data/lower/new33/ledger.txt.gz
(cd lean && lake build Fto.Lower.Body33)
~~~

Omit the inverse flag to reproduce the original scan. Multiple witnesses
may race, so new runs can produce different words. The stored inputs
must regenerate the frozen uncompressed ledger exactly. The two CPU
files record successes with 3,000 and 20,000 ms caps, respectively.
The six fixed words are entries 30 through 35, reindexed by the sorted
corner table. Every supplied word has to solve its claimed start.

The 512-bucket scan had 13,609 exact matches and yielded 1,918 orbit
representatives. Folding the 792 inverse pairs at claim time required
only 1,153 reconstructions. Both methods yielded 1,944 representatives
after inverse replay, including 11,467 corner rows. Positive coverage
of the remaining 16 orbits used earlier and CPU witnesses. The full and
compact Lean proofs both bind to the body of case 33. Neither depends on
an assertion that the sample covers the search space.

## Other experiments

- `six_group_scan.py` surveys the target and translation stabilizers.
  The count of open classes changes when new witnesses enter the bank.
- `six_hot.py` times the fused ARM64 transform and filters against
  synthetic rows and planted hits. `six_sample_score.py` compares
  schedules under a uniformity assumption. Neither certifies a speedup
  on a full search.
- [Whole-axis meeting](six_prune.md) reduces the projected incidences
  for an alternative search. It has only been tested on the projection
  and small raw walks.
- `six_block_more.py` tested repeated powers and threefold symmetry on
  eleven other targets. Neither restricted trial supplied a word.

## Reusing Lean checks across families

Run `python3 -B lower/h200/orbit_plan_count.py` to enumerate plans for
the 1,448 complete bodies. Equal stabilizers induce the same corner
representatives and routing network. The script reads the native body
orientations of the supplied ledgers. Its result counts potential
certificate inputs and does not check solution words.

| Quantity | Count |
|---|---:|
| Distinct action sets | 23 |
| Words without symmetry | 16,680,960 |
| Words after symmetry | 2,188,216 |
| Largest stack of images | 13,728 |
| Available routing lanes | 16,384 |

The [compact certificate](../../lean/Fto/Examples/BodyOrbit.lean)
checks this construction for one body. Reusing a network for another
body still requires proving that the actions preserve its edges and
centres and verifying that body's representative solutions.

The [full replay](ORBIT_FEED.md) subsequently checked all 1,448 complete
bodies in 193 groups using the 23 plans. The [generic trial](six_generic.md)
separately verified 49,437 rows across 1,152 partially covered bodies.
The latter still have uncovered rows. The [boundary experiment](EXTEND23.md)
uses 340 supplied 23-turn paths out of the 728 certified order-six starts.
