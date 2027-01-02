# Deciding a distance bound for one regular FTO position

The question is whether a specific position T has a solution of length at most 23. The default split enumerates up to 11 turns from the target and up to 12 turns from the solved frames. If the two sets meet, the recovered answer is replayed on both 60 native sites and 72 geometric stickers. A complete separation excludes solutions through 23, conditional on correct native execution. It proves an exact 24 only if T also has a verified 24-turn construction.

Use a single TSV line with no header. The columns are an identifier, the 60 native bytes in hexadecimal in Data.lean order, and a forward scramble from solved, with one hexadecimal digit per native move. Uppercase face notation is reserved for human-readable displays. Centres with the same colour remain interchangeable and rotations are free.

## Running

Use a little-endian C++17 host with Python 3.10 or later. Run in the directory containing this file. The regression test generates the model in temporary storage. The first example after it restricts the search to a known meeting bucket of the 23-turn control. The default full run can be expensive. Each output directory must be new.

```sh
python3 -B single_target_test.py
python3 -B single_target.py run results/single-target/A.tsv --out planted --first 158720 --count 1
python3 -B single_target.py verify planted
python3 -B single_target.py run target.tsv --out complete --threads 12
python3 -B single_target.py verify complete
```

Pass `--model planted/model` to reuse a model with the reference digest. To repeat the depth-22 control, use A.tsv with `--base 8 --left 3 --right 3`. The default left and right continuation lengths are 3 and 4. A sample or an interrupted process cannot certify absence. For a partition into two equal jobs, run with `--first 0 --stride 2 --count 208444` and `--first 1 --stride 2 --count 208444` in two output directories and use `python3 -B single_target.py merge even odd`. Merge rejects overlaps, missing edge buckets, different model or source digests, mixed splits and different targets. The CPU implementation requires no rented hardware.

## Coverage argument

1. A path of length at most 23 has a split into lengths at most 11 and 12. Include all 12 solved frames. A shared midpoint up to an action preserving goals and conjugating turns gives a genuine solution. Undo both endpoint ties, the left frame and the orientation of T. The verifier reconstructs the raw midpoint and replays the resulting solution without trusting the hash table.
2. The graph has 416,888 edge orbits. For a site map V from a frame, keep the packed solved colouring S V and the 24 centre **site indices**. The colouring identifies the twelve distinct edges and the cyclic positions of each corner. It does not tell us which of three equal-coloured centres travelled to a site. Keeping the indices distinguishes paths that can have different effects on T. The search compares only regular colourings at the join.
3. For each symmetry sending X to c X p, choose the rotation r with c S p = S r and put A = r p⁻¹. Transport V to A V p and T to c T A⁻¹. Their product is c T V p. All target orientations are generated, with the first edge normalized by a pure recolouring. The verifier checks this set against the transported images of T. Taking the least lifted row over all tied edge transporters is therefore safe. See `lean/Fto/Lower/LiftedFrames.lean` and `MixedLift.lean` in the research repository.
4. Retain the complete lifted ball from zero through eight. Each new breadth-first layer drops duplicates within the layer and matches against the previous two layers. A still earlier match would contradict minimality of the predecessor because each move is invertible. All stored lifts are replayed. The layer counts from depth zero are 1, 1, 6, 56, 726, 9,341, 120,276, 1,545,965 and 19,855,181. The ball has 21,531,553 entries.
5. For continuation length k, include the ball itself and the images under all length-k continuations. The driver requires the base radius to be at least k−1. Any longer shortest path can therefore give its final k moves to the continuation and its other moves to the ball. A replacement representative of the prefix changes the orientation and conjugates future turns. No last-move restriction crosses that boundary.
6. In normal mode, within a continuation combine repeated turns of one face and commute opposite faces. Three turns on the same axis always shorten. An opposite pair can start on the lower-index face in the coordinate frame at the start of that pair. When the first turn is transported, test the second face in its new coordinates. This retains a shortest representative. If starting with a shortest word in the site-map metric, any shorter representation would also shorten that word. The argument uses the actual split and never pads a reduced word. Raw mode keeps all continuations. The independent forward counts per seed for lengths one through four are 16, 208, 2,688 and 34,752 in normal mode.
7. Group left arrivals by their **destination** edge orbit and process a destination once for every group of source incidences that fits in memory. The right stream is shared across these incidences. The whole ordinary row is normalized under every residual edge tie on both sides. A full key has 14 corner bits and 48 centre bits. Linear probing compares full keys. A hash collision cannot suppress an unequal key. If a bucket requires several batches, the right side is reread for each.
8. A separate count recurrence tracks the last axis and a possible second face of an opposite pair. It predicts the arrivals independently of the backwards enumeration. The driver checks the incidence mass and per-bucket counts. A bucket with one side empty needs no row comparison. The verifier checks range identity, uniqueness, all scheduled bucket indices, the two global masses, reported visits, source and input digests, clean exit and positive witnesses. A timed solver miss has no role in an exclusion.

## Evidence limits

The implementation uses the lifted-shell primitives and graph in the pinned research checkout. The conditional mathematical lemmas do not prove that a particular CPU ran every operation correctly. The receipt checks are consistency checks. A further independent implementation or a formally checked negative certificate would strengthen an exclusion. The small audit compares complete endpoint sets with direct framed words and tests every generated row against the full native permutation. A known positive bucket is useful for path reconstruction, and gives no information about how long a complete negative run would take.


## Bespin controls and throughput

New computation used Bespin CPU only. No pod was started. The model and packed row conventions come from research revision 96a745e.

| Experiment | Result |
|---|---|
| Direct audit on ext0 | Complete four-turn endpoint sets agreed on both sides, including all solved frames |
| Tied midpoint | The two-turn halves of native word 0134 met in edge orbit 1,881 in both modes |
| Partial and corrupt records | Checks rejected a missing range, a repeated range and truncated output |
| Depth-20 negative control on A | 416,888 groups, 4,500,092,957 arrivals per side |
| Depth-23 reconstruction | A yielded a 23-turn answer in group 158,720. A separate test on ext0 recovered one in group 70,335 in both modes |
| Full-permutation replay | Group 701 on ext58 matched all 2,448,396 left and 2,306,384 right arrivals |

For ext58 there are sixteen distinct orientations after normalizing the first edge. The raw 11+12 plan has 2,822,549,751,217 arrivals. Keeping the normal continuations and the whole starting ball lowers that to 1,674,659,597,681 before any repeated reads. Both figures include the short cases. They count generated rows and can include duplicates. They are not counts of distinct puzzle positions.

In the same 72 groups of ext58, starting at 701 and stepping by 2,599, normal mode visited 287,308,732 rows and raw mode visited 485,753,297. With four CPU threads the measured join times were 10.3532 s and 14.9717 s, respectively. The machine was also running other work. This is a small controlled comparison. It does not give an A40 runtime or establish absence through 23 on ext58. A separate solver found and replayed a 23-turn solution for that target.

## Candidate screening

The two batches are examples of a cheaper step before exhaustive search. For the first batch, 25 proposed 24-turn constructions have verified answers through 23. For the second, all 24 individual centre-pair targets have verified answers through 23. These statements concern only the specified full positions. Other positions sharing the same pair of centre arrangements can be different.

```sh
python3 -B single_target_verify.py
python3 -B single_target_verify.py results/single-target-peaks
```

The first batch has one 20-turn solution, one 21-turn solution, five 22-turn solutions and eighteen 23-turn solutions. The second has two 21-turn solutions, five 22-turn solutions and seventeen 23-turn solutions. These are upper bounds. Every answer is replayed, regardless of how it was found. A timed miss is left pending.

The screening helper takes a candidate list, a new output directory, and optional native banks, three-turn CSVs or verbose CPU solver logs. Use `--bank`, `--triples` or `--log` repeatedly. It writes pending.in in face notation. For the recorded trials the solver was omelettehedron 199a29026d4630cc1fa867d7e6246ef08ff68825 on its medium tier. The original 24-turn handoff used up to 9, 44 and 145 seconds per remaining target in successive orientations. The separate peak handoff used up to 12 and 48 seconds. These time limits affect the cost of discovery only.


## Complete negative control

Bespin checked A at depth 22 with the matching 11+11 split, base eight, normal continuations and twelve CPU workers. Every one of 416,888 edge groups was covered exactly once. Each side supplied 57,898,346,017 rows, matching the independent recurrence. No match was found. The search reported 975.744 s in the join after 3.056 s of setup and used a peak 3,899,788 KiB of resident memory. The same machine also ran other CPU work.

Together with the verified 23-turn answer, this reproduces the known exact distance of A, conditional on native search completeness. A has a single normalized orientation. The timing does not estimate the cost of excluding through 23 for a less symmetric target. The positive runs at depth 23 were intentionally restricted to known meeting groups. No new depth-23 exclusion was obtained.

The two handoffs are disjoint under all 576 symmetries. To replay them together from this directory, run the following command.

```sh
python3 -B single_target_verify.py results/single-target results/single-target-peaks
```

