# Shortening existing 23-turn ledgers

For the later work see the [experiment register](../../docs/research/experiments.md), [B03](B03Classification.md), [named slices](NamedSlicePortfolio.md) and [centre-pair test](Fiber12Preflight.md). The original shortening experiment follows.

Run `python3 -B upper/construct23/shorten.py` from the repository root.
The experiment replays the eight archived neighbor ledgers in the native
60-site model, applying the universal replacements verified in
[the cancellation study](../fmc31/README.md) and their goal-preserving
symmetry images. Every replacement is checked on individually labelled
sites. All resulting solutions are replayed.

The 92,160 source words include 15,951 of length 23 and 34,713 of
length 22. The 720 distinct rules shortened eight length-20 and sixteen
length-21 words by two turns. None of the length-23 words shortened.
Consequently this experiment adds zero new words eligible for the
unconditional one-turn neighbor extension. It does not exclude other
replacements or solutions. The existing global upper bound is unchanged.

## Two-turn splices

`python3 -B upper/construct23/two_turn.py` tests pairs of incoming
turns against the first three moves of each archived word. A cached
identity-action check validates each replacement. The source ledgers
are replayed before the splice test. The sequential comparison applies
the existing one-turn rule twice. The short-prefix search is sufficient
for the reported positives and is not an exhaustive solver.

`python3 -B upper/construct23/distinct.py` compares exact oriented
60-site states using only length-23 source words on both sides.

| Measure | Count |
|---|---:|
| Sequential distinct starts | 295,034 |
| Proposed distinct starts | 385,565 |
| Intersection | 38,169 |
| Proposed starts outside sequential coverage | 347,396 |

These counts retain orientations and can include states solved by
other methods. They do not establish new complete body families or
global coverage. The first script counted 724,680 source-word and
entrance pairs, including repeats. The comparison uses the full
sequential baseline to remove overlapping starts.

[Splice.lean](Splice.lean) proves the transfer for arbitrary states
given an action identity and a length bound. The identity and census
checks in Python remain external to Lean. The global 23-turn goal
remains open.

## Full comparison with completed families

Run `python3 -B upper/construct23/overlap_full.py`. The completed-body
index is `lower/h200/results/global-return-completed.tsv`. The comparison
canonicalizes bodies and then corners under each body's stabilizer.

The 347,396 oriented splice-only starts contain 237,828 full-state
symmetry orbits. Of these, 220,359 lie outside the completed-body index.
The starts occupy 1,316 canonical bodies. Symmetry expansion of the
splice results alone covers at most 4,575 corners on any one body and
completes zero bodies. The index includes complete families only.
Partial global masks and other constructions may cover additional
starts. Consequently 220,359 is an upper limit on the new global
coverage from these starts, before accounting for those methods.

The local full comparison took about 6.5 seconds. The general splice
transfer is Lean checked. The numerical orbit census remains external.

## Near-complete family gaps

Run `python3 -B upper/construct23/gaps.py` to compare the same
splice-only starts with the missing corner-orbit representatives in
`global-return-gaps.tsv`. The script checks the stabilizer order and
canonical representative convention for each touched body.

The splice set touches 27 of the indexed near-complete families and
fills zero recorded missing corner orbits. It therefore completes
zero indexed families. This comparison covers the 663-family gap
index only. Other partial masks and other global methods remain
unreconciled. Runtime was about 3.2 seconds on the local CPU.

## Individual receipt comparison

Run `python3 -B upper/construct23/partial.py`. This replays the 3,382
frontier-return rows and 341 rows from the four saved individual
solution files. Their combined symmetry orbits have zero intersection
with the splice-only orbits. The completed-body exclusion still leaves
220,359 candidate additional orbits. This is exact for the specified
indices and does not include every partially covered global family.
The run took about five seconds locally.

## Third-turn propagation

Run `python3 -B upper/construct23/three_turn.py 15951` to process all
length-23 source rows in the eight neighbor ledgers. Each source is
replayed. The script constructs and replays two-turn splice witnesses,
then applies the existing one-turn shortening rule and replays each
new distinct result.

The full run took 77 seconds locally. It found 1,036,718 distinct
oriented third-step starts, of which 613,041 were absent from the
642,430-start baseline generated from the same length-23 source rows.
These counts include symmetry equivalents and possible overlap with
other global methods. They do not certify any new complete family.
The baseline omits source words of length below 23. The two-turn
transfer theorem is in Splice.lean.

## Third-turn gap audit

Run `python3 -B upper/construct23/third_gaps.py 15951` to reproduce the
full third-turn search and test every symmetry image of each indexed
missing corner representative against its verified results.

The 613,041 starts beyond the two-turn baseline fill **zero** missing
orbits in the 663-family gap index. No indexed family closes. The audit
took approximately 90 seconds on the local CPU. This index contains
near-complete families and does not cover all incomplete families.
The global bound remains unchanged.

## Shorter individual receipts

`short_receipts.py` replays 3,723 saved words and applies the 720
symmetry-expanded rules. None of the 170 length-23 words shortened.
`discover.py` additionally searches every nine-turn window in those
170 words for an equivalent labelled action of length at most eight.
It uses two halves of at most four turns, and checks a planted
reducible word as a positive control. No replacement was found in
2,531 distinct windows. The search took about 11 seconds locally.
This excludes only those universal window replacements. It leaves
colour-dependent substitutions and alternative full solutions open.

## Color-dependent window search

`python3 -B upper/construct23/color_windows.py 7` searches for a
shorter path between the actual colored endpoints of every seven-turn
window of the 170 individual length-23 receipts. The same command
with 8 or 9 tests those lengths. The meet-in-the-middle search uses
up to window-minus-one turns and deduplicates labelled half-actions.
All proposed complete words are replayed.

The 7-, 8- and 9-turn runs each found zero improvements. Local runtimes
were approximately 2, 9 and 20 seconds respectively. A 10-turn pilot
on the first 12 receipts also found zero improvements in 19 seconds.
That pilot is not a full census. None of these searches excludes
alternative full solutions or changes to longer portions of a word.

## Direct gap extension

`python3 -B upper/construct23/extend_gaps.py 4` extends each of
3,723 archived individual receipts by up to four incoming turns,
respecting the total 23-turn budget. It checks the frozen
`global-return-gaps.tsv` representatives after transporting each
solution to its canonical body and stabilizer representative. It
visits 160,495,867 path nodes and fills 34 representatives in rows
0, 208 and 642. No family closes. The counts are canonical corner
representatives, with no stabilizer weighting.

`python3 -B upper/construct23/extend_gaps.py 4 --wave` repeats
the search using the family-wave batch hits and shared evidence.
Use depth 0 for the direct bank alone. The extended wave bank has
3,806 representatives, versus 3,729 direct representatives.
Of the 77 additions, 20 also occur in the first 34. Thus 57
remain beyond both banks. The five closed rows 62, 134, 197, 212
and 247 already close in the direct wave bank. There are zero new
family closures from these extensions.

`gap_certificate.py` checks the 34 canonical receipts and
reproduces `Gaps.lean`. Add `--extra` to check the 57 additional
receipts and reproduce `ExtraGaps.lean`. Add `--write` to regenerate
the Lean source. From `lean/` run
`lake env lean ../upper/construct23/Gaps.lean` and likewise for
`ExtraGaps.lean`. Both use kernel-checked packed replay. These
theorems certify the listed native states. They do not establish
global coverage or the cost of unchecked families.

## Singleton and cascade checks

The local positive-only solver searched the nine still-open original
singleton rows 104, 163, 216, 429, 434, 452, 505, 607 and 640 for
three seconds each. It found no solution. A separate run on the
new singleton in row 91 also found none. These timeouts provide no
distance lower bound. `singletons.py` requires the existing release
`target-cpu` binary and generates its pruning tables in memory.
It rotates each physical input into the solver's fixed-corner frame
and maps returned turns back before replay. Pass row numbers to
restrict a run.

`python3 -B upper/construct23/extend_gaps.py 4 --cascade` extends
the combined gap receipts once more. The 54,992 visited nodes added
zero representatives to the 3,806 already found. This is a bounded
extension of the saved words, not an exhaustive 23-turn search.

## Targeted follow-up and current count

The three-second runs found no solutions on ten singleton requests.
With reusable pruning tables, the 15-second runs found two singleton
solutions and nine solutions across the doubleton requests. The
60-second follow-up found five solutions for newly exposed singletons.
The final 60-second pass found five further singleton solutions.
Every accepted search result was replayed in the native and physical
models. A timeout is an unknown result.

The corresponding kernel-checked modules are `SingletonGaps.lean`,
`DoubletonGaps.lean`, `RoundThreeGaps.lean` and
`RoundFourGaps.lean`. Generate or check them with
`gap_certificate.py --singletons`, `--doubletons`, `--round3` and
`--round4` respectively. Use `--write` to regenerate.

Run `python3 -B upper/construct23/coverage.py` for the combined
frozen-panel count. Relative to the 3,729 direct wave representatives,
the listed banks add 98 canonical representatives. Their stabilizer
orbits contain 116 oriented corners at the fixed canonical bodies.
Thirteen additional rows close, for 18 closed rows including the five
direct-bank closures. This relies on the frozen gap index to account
for the previously covered corners. The Lean modules check individual
new solutions, not the global completeness of that index.

`singletons.py` uses the existing `upper/target/release/target-cpu`
binary. Set `FTO_MILLISECONDS` for the per-position time limit,
`FTO_GAPS` for the number of remaining representatives in a row,
and `FTO_OUT` for the output filename. Pass row indices to restrict
the search. `FTO_TABLES` can point to a scratch directory with the
solver's pruning tables. `warm_tables.rs` builds these using
`Tables::load`; the generated tables occupied about 989 MiB on the
test machine. The default uses in-memory generation and avoids this
disk cache. Keep output filenames distinct across search rounds.

## Rounds five and six

The 180-second search solved the three remaining singleton rows
104, 163 and 607. A 90-second search solved both remaining gaps
in rows 451, 616 and 635. The six doubleton words and three singleton
words pass native and physical replay and the kernel checks in
`RoundSixGaps.lean` and `RoundFiveGaps.lean`.

The current frozen-panel audit has 107 additional canonical
representatives beyond the direct wave bank. Their stabilizer
orbits contain 127 oriented corners at fixed canonical bodies.
Twenty additional rows close, giving 25 with the five direct closures.
All frozen-panel rows with at most three original gaps now close.
Use `gap_certificate.py --round5` or `--round6` to reproduce the
respective Lean source. No global diameter conclusion follows.

## Splice propagation and round seven

`extend_gaps.py 3 --splice` applied the one-, two- and three-turn
splice rules to the newly found targeted receipts. It added two
canonical gaps in rows 183 and 225. A further
`extend_gaps.py 3 --propagate` pass added none. The two new words
pass the kernel check in `SpliceGaps.lean`.

Round seven solved the twelve remaining gaps in rows 234, 645 and
652. `Round7Gaps.lean` checks the solutions. The frozen-panel count
is now 121 additional canonical representatives, or 141 oriented
corners at fixed canonical bodies, and 23 additional complete rows.
Together with the five direct closures, that is 28 complete rows.
Use `gap_certificate.py --custom 7` to check the generated module.

## Round eight

All 20 requested gaps in rows 88, 179, 625 and 634 were solved and
replayed. `Round8Gaps.lean` checks the words in the kernel. The panel
now has 141 additional canonical representatives, covering 169
oriented corners at fixed canonical bodies. There are 27 additional
closed rows and five direct-bank closures.

## Round nine

All 48 gaps in eight rows returned replayable solutions.
`Round9Gaps.lean` passed the kernel check. The panel now has 189
additional canonical representatives, 217 oriented corners at fixed
canonical bodies, and 35 additional closed rows. There are 40 closed
rows including the direct bank.

## Rounds ten and eleven

The three seven-gap rows and nine eight-gap rows were solved in full.
All 93 words passed native, physical and Lean replay using
`Round10Gaps.lean` and `Round11Gaps.lean`. The panel now has 282
additional canonical representatives and 355 oriented corners at
fixed canonical bodies. Forty-seven additional rows close, making
52 closed rows including the direct bank.

## Rounds ten through thirteen

Rounds ten through thirteen solved 21, 72, 9 and 81 requested
representatives respectively. Each batch passes native, physical and
Lean replay. The panel has 372 additional canonical representatives
and 451 oriented corners at fixed canonical bodies. Fifty-nine
additional rows close, giving 64 closed rows with the direct bank.
Use `gap_certificate.py --custom N` for the numbered Lean modules.

## Full-family certificates

The 59 additional closed rows now have complete, independently replayed
11,520-corner ledgers and kernel-checked Lean proofs in
`families/bundle/`. The manifest records the body, ledger and Lean
SHA-256 digests, maximum length, and number of length-23 words. The
59 bodies are distinct, giving 679,680 fixed-body corner rows. The
five direct-bank closures are excluded from this bundle. Each theorem
uses `GlobalRadius.cover` to extend its fixed-body replay to the
appropriate legal symmetry class. `families/Family15.lean` is an
uncompressed example of the generated source.

The original reconstruction lacked 16 words outside the frozen gap
list in 11 rows. `repair_words.tsv` contains explicit replacement
solutions for those positions, checked on both the native and physical
models. The full ledgers independently replay all corners, including
these replacements. The original missing words do not imply a gap in
the earlier global search. They show a difference between its coverage
index and the available reconstruction inputs.

From `lean/`, with the project built, verify the bundled sources and
all ledgers using

```sh
lake env python3 -B ../upper/construct23/family_proofs.py --check \
  --out ../upper/construct23/families/bundle
```

To reconstruct from the archived search inputs, use a new scratch
directory and a new bundle directory. The second pass adds two-hop
reconstruction for any remaining families.

```sh
lake env python3 -B ../upper/construct23/family_proofs.py --closed \
  --work /private/tmp/fto-construct23-first --out /private/tmp/fto-construct23-bundle
lake env python3 -B ../upper/construct23/family_proofs.py --closed --missing --ring \
  --work /private/tmp/fto-construct23-second --out /private/tmp/fto-construct23-bundle
```

The full-family proofs cover these specific bodies and their allowed
symmetries. They do not prove the global 23-turn bound. Compare against
other independently constructed families before adding global counts.
