# Complete 63142750a89b body

All 11,520 corners over this edge arrangement and solved centres have
solutions of length at most 23. From lower/h200, replay as follows.

    python3 -B global_checker_exit3_family.py /tmp/fam039.txt /tmp/Fam039.lean
    gzip -dc results/global-reverse3/four/family.txt.gz | cmp /tmp/fam039.txt -
    python3 -B global_checker_exit3_audit.py /tmp/fam039.txt
    cd ../../lean
    lake env lean -j1 /tmp/Fam039.lean

The emitted theorem covered uses GlobalFamily.family for every legal
sameBase target. On Lean 4.37.1 its axiom report lists propext,
Classical.choice and Quot.sound. The independent checker uses labelled
corner permutations, checks their visible images are bijective, sorts
those images, then replays the ledger. The body stabilizer has order two
and the 11,520 rows represent 5,792 paired symmetry classes natively.
This is not an incremental global count. No historical deduplication
beyond the frozen panel was applied.

Ledger SHA256 65ad2e5e795f48920b32441d25db9c8ee040979b31892634069e352b290df166
uncompressed. Generated Lean 7188e491593a2cfed3a78b3970bb20cd91efd679c8c6b1ff6d65286ce5a709d3.
Solution counts by length 18 through 23 are 2, 21, 104, 570, 2775, 8048.
These are witness lengths, not exact distances. Goal-frame counts in
native order are 629,1124,1508,1107,2305,2189,265,255,423,645,636,434.

## Last shared pass

    python3 -B global_checker_reverse3.py /tmp/all.tsv --four
    python3 -B global_checker_reverse3.py /tmp/inverse.tsv --four --inverse
    python3 -B global_checker_exit3.py /tmp/all.hit /tmp/all.tsv
    python3 -B global_checker_exit3.py /tmp/inverse.hit /tmp/inverse.tsv

Four opening turns ending A, then one projected T A step, then meet
the reverse three-interruption index. Five B runs now use the same
longest-run lookup. A first run shorter than three is omitted because
the first interruption can then fit inside the previous seven-turn
opening. This last pass only seeks positive witnesses.

| Stage | Forward | Inverse |
|---|---:|---:|
| Projected rows | 123 | 85 |
| Products | 1579881912 | 1066366876 |
| Probes | 16958486 | 9902592 |
| Direct distinct | 3134 | 2252 |
| After paired transport | 5429 | 4001 |
| Against frozen six-turn gaps | 1398 | 1012 |
| Increment after seven, forward first | 37 | 13 |

That takes 11,417 to 11,467. remaining.txt is the 28 representatives of
the last 53 corners. direct.tsv stores state SHA256 and solution, verified
again before symmetry transfer. A bounded target-cpu positive screen
(upper/construct23/residual23/direct.py) used 200,650,1500,3000 ms on
28,14,7,4 representatives with 14,7,3,1 hits. Eight paired orientations
of each of three remaining classes at 400 ms added zero. Reciprocal
solved-centre inverse search (3500 ms) supplied two after transport back,
and the last direct attempt (10000 ms) succeeded after 4.054s.
These 53 singleton repairs are included in the theorem. Search timeouts
and the completeness of the native enumerators are not proof premises.

Local measured times, not a single timed deployment. Forward and inverse
four-interruption projections 3.67s and 3.78s incl compile, joins 5.15s
and 3.21s excluding compile. Earlier stages are itemized in the parent
and seven reports. Direct search calls total 52.245s excluding solver
startup, including 9.6s of zero-yield orientation checks. Full ledger
assembly, dual replay and Lean generation 0.79s. Kernel verification
7.10s with prebuilt imports.

Archive check at completion compared all 288 distinct noncorner images
under the 576 paired actions (stabilizer two) against two coordinator
snapshots. Zero matches in each. The sets may overlap one another.

* 3,454 fixed-width 36-byte records in refresh-audit/symbolic-region/prior.bin
  SHA256 c5078e646a6eec097c7ebd185f174ca5c9c85755adc2be42653e1de52cc6defa.
* 11,879 hex records in outputs/completed-11879.txt
  SHA256 c829a6a6c3e078992af7d4960d12c30dae409b4b9d1afee91d8c3795dd73c105.

No deduction of novelty relative to all historical partial inventories.

## Eight adjacent palettes after both three-interruption banks

    python3 -B global_checker_reciprocal_gaps.py /tmp/before039.txt
    gzip -dc ../h200/results/global-reverse3/reciprocal-left.txt.gz | cmp - /tmp/before039.txt
    python3 -B global_checker_four_panel.py /tmp/four039
    python3 -B global_checker_reverse3_proof.py /tmp/four039/added.tsv /tmp/Four039.lean
    cd ../../lean
    lake env lean -j1 /tmp/Four039.lean

The input is the exact 9,180-row complement from the forward and reciprocal
six- and seven-opening panel. Per direction, count distinct corners
after replay in both models. The forward direction owns ties.

| Neighbour | Forward new | Reverse including ties | Reverse net | Left |
|---|---:|---:|---:|---:|
|1|191|132|98|803|
|2|233|131|105|894|
|3|230|139|105|745|
|4|250|137|104|794|
|5|187|133|100|765|
|6|254|153|113|878|
|7|261|154|113|741|
|8|213|136|101|902|

Both controls reproduced 3,134 and 2,252. All 2,658 additions passed
packed Lean replay with propext, Classical.choice and Quot.sound.
Native union 85,638/92,160. No complete neighbour. Remaining 6,522
positions use 4,567 distinct raw corners, with maximum multiplicity six.
No external novelty assumed. Setup 0.956s including compilation, forward
9.294s and reciprocal 6.744s including verification (native scans 6.222s
and 4.768s). Excludes imports, prior generation, file export and Lean.

For dense streaming, mapping.json is indexed by the projected source
frame j. Decode p and c as 60 bytes each. For complete forward-order
route w from that projected bank, take z = play(solved,undo(w)).
The physical output is x[i] = c[z[p[i]]] and the solution is w with
each move m replaced by turns[m]. This direction starts at solved,
independent of j. The frame selects the transport. Each projected
skeleton passed edge, inactive palette and conjugated goal checks across
all three inverse inventories. Arbitrary routes outside those inventories
need separate membership checks. No inversion of visible colours.

## Local substitutions and cross-body exchanges

Freeze the original 6,522 gaps throughout. One retained solution per
covered position, shortest then lexical among the saved receipts.

    python3 -B global_checker_panel_splice.py /tmp/short039.tsv 5
    python3 -B global_checker_panel_exchange.py /tmp/short039.tsv /tmp/ex039.tsv
    sort /tmp/short039.tsv /tmp/ex039.tsv > /tmp/both039.tsv
    cmp /tmp/both039.tsv results/global-reverse3/four/splice.tsv
    python3 -B global_checker_panel_exchange.py /tmp/both039.tsv /tmp/seam039.tsv --seam
    python3 -B global_checker_panel_exchange.py /tmp/short039.tsv /tmp/explus039.tsv --control-bank
    python3 -B global_checker_reverse3_proof.py /tmp/both039.tsv /tmp/Splice039.lean
    cd ../../lean
    lake env lean -j1 /tmp/Splice039.lean

Five-turn substitutions gave 30 distinct additions from 39 occurrences
in 6.43s including build, or 4.67 per second. Exchange indexes exact
intermediate bodies at turns 1 to 10. Each distinct source-body and
prefix pair transports the same donor corners, so process it once.
A donor matching the current corner only recreates an existing state.
The initial ungrouped scan was interrupted and excluded from timings.
Grouped scan 5.12s including 2.20s build, 77,076 prefixes, 380,093 eligible,
11 additional (2.15/s), all cross-body, nine at cut three and two at four.
Adding the solved-centre ledger as donors reproduced the same 11 in 5.93s.
Retaining shortest donor per corner and signed first move and allowing
24/25 reduced by one boundary merge or cancellation took 5.98s including
2.72s build. 5,752 over-budget pairs admitted, same 11, zero gain.
No claim about deeper cancellations or commuting substitutions.

All times are isolated CPU observations excluding prior generation and
Lean. Earlier singleton repairs yielded 53/52.245s including symmetry
on a different body and gap distribution, so rates are not matched.
Both models and packed Lean checked the 41 additions (standard axioms).
Native complement splice-left.txt.gz contains 6,481 fixed-site rows.
