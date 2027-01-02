# Four checkerboard runs on shared180

Run `python3 -B global_checker_four180.py /path/to/shared180/benchmark.json /tmp/replay.tsv` and compare with global_checker_four180.tsv. Adjacent baseline.tsv and union-86609.tsv are required. All three inputs are hash pinned. Columns give zero-based task, native target, solving moves, baseline membership and frozen union membership.

The edge test includes empty runs and all 12 final frames. It checks generator closure of the 81 edge permutations per side and frame normalization. Splitting after two runs and reversing the rest gives no three-run alignment and no ABAB alignment. BABA has one alignment on the main edge and two on the transfer edge. These results apply to all centres and corners on those edges.

Write the four actions as P Q U V. For fixed edge trits, each has 11,520 choices. This uses the checkerboard factorization into edge and corner actions, with each action represented by a zero-edge permutation followed by its trit representative. The native test checks the zero-edge group fixes the same-side palette pointwise. Thus on A sites only P and U vary and on B sites only Q and V vary. Remove the final frame first. For each palette index the first variable action followed by the fixed intervening permutation on solved colours. Check injectivity on the actual colours. Undo the final fixed permutation if any and the second variable action on the target. Equal keys give exactly the compatible pairs. Repeated colours could destroy injectivity on other starts, in which case the program aborts and a multimap would be required.

The residual criterion is that no compatible pair from each list has combined BFS cost at most 23 and the requested final corner image in interleaved order P Q U V. Merge over all edge alignments. This within-schedule complement says nothing about longer alternations. Every retained solution is replayed in both models.

On the whole main panel, fixing A colours gives 360 compatible pairs. Convolve their costs with unrestricted Q,V costs to cap supply at 5,465,504. Fixing B colours gives 348 pairs and at most 4,017,057 products. Even allowing duplicates and counting the common body twice, at least 8,506,089,919 of 8,515,572,480 positions are outside four runs at cost 23. This is a native conditional ceiling.

On the eight preselected bodies, distinct yields were 4,0,0,0 and 52,15,18,38. The 127 positions intersect baseline in 57 and union-86609 in 115. Task gains against the latter are 1,0,0,0 and 3,0,4,4. The second group lies outside the main panel. No global novelty or Lean census claimed.

## Five runs and updated overlap

Run `python3 -B global_checker_four180_refresh.py /path/to/shared180/final-91682.tsv`. Reconstruct each start by reversing the solving sequence from its goal frame. All 127 match by task and all 60 sites, so the earlier 12 additions are superseded for this snapshot.

Run `python3 -B global_checker_five180.py /path/to/shared180/benchmark.json`. For each starting side the first two trit actions have 6,561 distinct edge products. Invert the frame and last three edge actions and query this table. For each resulting layout convolve the five positive-length run histograms by trit and retain degrees through 23. Empty or identity runs can be deleted and adjacent equal sides merged, leaving the existing four-run test or fewer. No shorter layout exists on either edge. The argument assumes the faithful checkerboard corner and edge action model and legal product census. Each product reaches one fixed-frame state after its final rotation. This upper bound deliberately counts collisions.

| Edge | Four runs | ABABA layouts | BABAB layouts | Total products through five | Missing at least |
|---|---:|---:|---:|---:|---:|
| Closure | 2,806,546,302,542 | 182 | 96 | 261,738,966,309,155 | 1,311,940,956,890,845 |
| Ordinary | 5,923,321,432,239 | 72 | 96 | 156,470,366,144,523 | 1,417,209,557,055,477 |

Each denominator is 369,600² × 11,520 = 1,573,679,923,200,000. These bounds apply across the entire edge fibre. They do not establish how much of the smaller benchmark slice is missed. The native test took 6.28 seconds locally. More alternations remain possible.
