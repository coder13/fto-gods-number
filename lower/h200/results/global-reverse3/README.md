# Three interruptions on the 63142750a89b edge

Fix the edge permutation in zero-based hex and the B-face centres at
solved. The projected stripe has 369,600 active palettes × 11,520 corners.
Use any of 12 goal frames. Read scrambles outward from solved. Allow
six arbitrary opening turns or fewer, then four B runs separated by
three signed A turns. See ../global-ordinary184/reverse.md for the prior
two-interruption obstruction and the independent legal product premise.

From lower/h200, run

    python3 -B global_checker_reverse3.py /tmp/projected.tsv
    cmp /tmp/projected.tsv results/global-reverse3/projected.tsv
    python3 -B global_checker_reverse3_cap.py /tmp/projected.tsv --audit
    python3 -B global_checker_reverse3_lift.py /tmp/projected.tsv /tmp/solutions.tsv
    gzip -dc results/global-reverse3/solutions.tsv.gz | cmp /tmp/solutions.tsv -
    python3 -B global_checker_reverse3_proof.py /tmp/solutions.tsv /tmp/ReverseThree.lean
    cd ../../lean
    lake env lean -j1 /tmp/ReverseThree.lean

## Projection and capacity

Within the opening, reduce adjacent equal faces, order opposite commuting
turns and absorb a trailing B turn into the first B run. There are
3,034,669 retained openings. On edges and B-face centres, B acts as
four independent trits T. Work backward from the target through T then
an A turn. The trit opposite that turn commutes across it, so 27 × 8
choices per interruption suffice. The omitted trit is absorbed in the
next T, or in the join. This is an unpriced projection step only.

At the join, identify equal projected states up to T and pure frame
relabelling. Try all three labels in the first triple as label 24.
After each relabelling, rotate each triple to put the smallest label
first, moving the corresponding centres too. Take the minimum of three
fingerprints. Equal orbits give equal minima. All tied rows are retained
and replayed exactly with every frame and trit so collisions cannot hide
a route. No projected matches occur through two interruptions. The 120
three-interruption matches took 2.74s locally including compilation.
Columns are interruption count, initial frame, opening length and
projected scramble (one B representative per trit vector).

Restore the three independent choices of opposite trit at each seam.
All 3,240 allocations are distinct in the tuple of frame, opening,
A turns and B trit vectors. For any one allocation, multiply the four
length polynomials for the B trit vectors. Sum coefficients up to 20
minus the opening length. This gives 8,172,278,528 products before trimming.

Choose a representation minimizing total length and then lexicographically
minimizing the four B lengths. If a B run before A has a shortest ending
on the opposite face, commute the last turn into the next run. This
decreases the total or improves that tie-break. Therefore we may remove
any such run from the corresponding polynomial. This does not rely on
the spellings of the stored paths. A separate BFS on the B corner and
edge transition tables matches all 81 full and 324 trimmed histograms.

The resulting upper bound is 3,404,747,355 of 4,257,792,000 positions,
leaving at least 853,044,645 outside this restricted fixed-side language.
It counts with multiplicity. It does not exclude switching sides or
longer openings. These numerical exclusions are native, not Lean proofs.

## Constructive subset

Cap each pair of consecutive B runs (first two, last two) at seven
turns. Enumerate shortest B actions, retaining the whole 60-site
permutation and one realizing scramble. Join on the active centre colours
after the second interruption. All trit shifts are used without the
seam filter because moving a turn across the midpoint could violate
a half budget. Retain the exact corner outcomes. Test the original
body and all eight variants given by a three-cycle of the first sites
of three different A faces. Apply paired symmetries within this panel.

Direct counts in generation order are 1495, 1562, 1431, 1517, 1458,
1500, 1406, 1409 and 1424. The first body reaches 2760 by symmetry,
including solved corners (solution 6fc3645703e547e3618c360). No other
count changes. The resulting 14,467 different states all passed both
puzzle replays. The local run took 6.33s including B setup and replay.
The gzip TSV contains 60-site hex and forward solution from that state.
Uncompressed SHA256 6463dd9333d8c877a4cced6f6763046a8e6d9d65ae897030ce45519c296dac28.

Generated Lean source SHA256 55af6fed7c389533d1dd70ac0db7b47de4ab85918d6b52633fe7511cf17ab6cb.
Lean 4.37.1 checked Fto.ReverseThree.covered for every packed lane
in 24.87s with propext, Classical.choice and Quot.sound. Lane provenance
and distinctness are native. No complete body or global novelty claimed.

## Uneven continuation

Run global_checker_reverse3_lift.py with the same projected input, a new
output file and --uneven. Each individual B run still costs at most seven.
Each half may now cost eight, subject to the shared total limit. The 18.83s
local run had 3,502,643 left and 3,687,320 right records and 93,916 physical
matches. The original body reaches 3,030 direct and 5,222 after symmetry.
The eight neighbouring counts are 3105, 2847, 3002, 2984, 3080, 2864,
2875 and 2952. The union contains all 14,467 initial states. Filtering
the new sorted rows by absence of the state hex in solutions.tsv.gz
gives extra.tsv.gz (14,464 distinct new states). We retain the original
proofs even where the second run shortens the solution.

Uncompressed extra SHA256 212f9d2b65de1d4ba9fe51183b98c1979b1ba7877c1d7b45637c3aaba2c3c9f5.
Use global_checker_reverse3_proof.py on the decompressed extra file
as a separate standalone Lean module, SHA256
671dc24ff4085857a16e7317dbf4d1bc579f19ba8e87e128a1ce51906bd634e2.
Kernel replay passed in 25.54s with the same three standard axioms.

## Inverse-edge transfer and first-interruption ownership

    python3 -B global_checker_reverse3_lift.py results/global-reverse3/projected.tsv /tmp/first.tsv --by-first
    python3 -B global_checker_reverse3.py /tmp/ip.tsv --inverse
    python3 -B global_checker_reverse3_lift.py /tmp/ip.tsv /tmp/iw.tsv --inverse --by-first --uneven
    python3 -B global_checker_reverse3_transfer.py /tmp/iw.tsv /tmp/ie.tsv
    python3 -B global_checker_reverse3_proof.py /tmp/ie.tsv /tmp/Inverse039.lean

Run from lower/h200. Check Inverse039.lean as a separate module as above.
The inverse trial retains solved centres only. It found 63 projected routes,
all with three interruptions, and 1,946 concrete hits after symmetry.
The fixed-B cap for that inverse stripe is 1,211,150,913. The inverse
edge is not a paired image of the original. For each solved-centre
inverse state with solution w, play w from solved, transport back to
the original body via all matching symmetries and replay the transformed
inverse of w. This uses concrete solutions, not an assumption that
arbitrary coloured states admit a unique inverse.

Of 1,946 transported hits, 853 overlap the earlier original-body union.
The 1,093 disjoint rows in inverse-extra.tsv.gz passed the Lean kernel
(3.12s, standard three axioms). Original body total 6,315 with 5,205
uncovered. Nine-body total 30,024. Local timings 2.87s for inverse
projection including compile and 5.48s for the uneven lift and dual replay.

The --by-first option selects just the solved-centre target and prints
total hits, exclusive hits, then marginal hits in the order below.
The group refers to the source scramble before the symmetry swap.
All groups include their paired images. Rows before deduplication across
groups must not be summed. The two experiments use different half caps.

| First | Original balanced | Exclusive | Marginal | Inverse uneven | Exclusive | Marginal |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 213 | 165 | 213 | 60 | 46 | 60 |
| 1 | 1119 | 907 | 1093 | 85 | 63 | 83 |
| 2 | 246 | 176 | 218 | 320 | 252 | 308 |
| 5 | 146 | 110 | 130 | 322 | 275 | 304 |
| 8 | 538 | 398 | 436 | 142 | 105 | 121 |
| 9 | 149 | 103 | 109 | 144 | 104 | 126 |
| 10 | 238 | 184 | 192 | 725 | 625 | 651 |
| 13 | 487 | 369 | 369 | 353 | 293 | 293 |

## Exhausting the four B-run costs on the original and inverse inputs

    python3 -B global_checker_complete3.py /tmp/more.tsv --control
    gzip -dc results/global-reverse3/complete-extra.tsv.gz | cmp /tmp/more.tsv -
    gzip -dc results/global-reverse3/remaining.txt.gz | cmp /tmp/more.tsv.gaps -
    python3 -B global_checker_reverse3_proof.py /tmp/more.tsv /tmp/Complete3.lean

Run the last output as its own standalone Lean module as above. Omit
--control to skip brute comparisons. Time including compilation, two
directions and physical replays 4.52s on a local CPU without controls.
Projection generation and kernel replay are separate.

Every B action is indexed by a permutation of the active centre sites
(11,520 choices) and trit vector (81 choices). These projections are
independent and faithful given the B-group order 933,120. BFS of the
joint graph supplies distances, realizing scrambles and right descent
masks. Use all seam shifts with the canonical commuting filter above.
For each product choose its earliest longest B run. Enumerate the other
three with the sum budget and enforce the strict tie break on earlier
runs. Suppose the exposed active colours at the two ends of the missing
run are L and R. Express L = seed u and R = seed v under the active
permutation group. A match exists only in the same orbit. All solutions
to L g = R are g = inverse(u) s v for s stabilizing seed. The table
contains all 369,600 colours in 66 orbits. The missing trit vector is
fixed, so a direct distance and descent test finishes the join.

| Input | Products | Three-run probes | Matches | Distinct | With paired images |
|---|---:|---:|---:|---:|---:|
| Forward | 3,404,747,355 | 14,509,269 | 9,285 | 4,635 | 7,356 |
| Inverse | 1,211,150,913 | 6,373,744 | 2,808 | 1,570 | 2,904 |

The two product totals agree with the independently computed polynomial
counts. The optional four-loop control compares every matched tuple on
5,273,005 and 5,218,342 products respectively (10 and 12 matches).
The body swap exchanges finishing sides. Inverse hits use the exact
reciprocal replay above. All matched scrambles are verified and the
two original-body sets overlap in 1,861 positions. Their union contains
every earlier one of the 6,315, plus 2,084 newly checked here. The
3,121 remaining corners comprise 1,574 body-stabilizer orbits. The
sorted representative file is full 60-site hex, one per line, SHA256
f36451d9ebb2111d2ed94655d0006fc12c30705896e7b989c9ec6f38ef7496f7
uncompressed. This residual is conditional on the native restricted
schedule, its projected inputs and group model. It cannot certify a
24-turn lower bound. No historical novelty check outside this panel.

Additional solution TSV SHA256 7b203b46b169010a58450d4fe99ce8fe1278eeac88227dac3a859df80cddd6c1
uncompressed. Lean source SHA256 d079a62cbb4f110fa72a48f275c11979a89f69b6aa025b5fac40546705b78cdf.
The kernel checked the 2,084 concrete lanes in 3.72s using the three
standard axioms. Nine-body total now 32,108 concrete states.
