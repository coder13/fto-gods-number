# Eight-neighbour stage certificate

This snapshot is a physical-frame audit of the eight non-control bodies in
`directed-validation/eight-g/panel.txt`. The source is the frozen inverse
stage 15 export. Panel numbering is 1–8, with source panel 0 excluded. A
corner rank is the zero-based index in `sorted(model.corner_tree())`, the
same ordering as the source's `combined-corners.in` and Lean's
`Fto.Fibre.corner`. The source's physical state is 60 bytes, with the
first 24 holding the corner row and the last 36 the fixed body.

## Results and scope

- The original indexed list has 846 distinct physical states.
- The stage-15 export supplies 607 distinct words, all independently
  replayed in both the native and geometric models. The 239 indexed
  remaining states are in `remaining.tsv`.
- The source bitmap initially has 851 holes on the eight bodies. Five
  are outside the original indexed list. Four of these acquire a bit
  in the later native bitmap without appearing in the 607-word export.
  One remains a bitmap hole at panel 6, rank 10333. The later full
  bitmap therefore has 240 holes, including the 239 indexed holes.
- Relative to the **earlier** bitmap plus the 607 explicit words,
  `stage15-residual.tsv` lists 244 obligations. All five
  non-indexed entries already have words in Global's `four/splice.tsv`.
  These are independently replayed and packed as
  `input/splice-supplement.tsv`. Adding them leaves the 239 indexed
  states in `remaining.tsv`.
- Global's later repair files supply 19 of those states, exported in
  `input/global-extra.tsv` with source hashes and per-row provenance.
  The resulting `lean-residual.tsv` has 220 states. Its source is
  reproduced by `extract_global_extra.py --check`.
- All eight `Neighbor*.lean` files kernel-check 631 packed replays
  and their physical body and corner rank alignment. They also check
  the rank lists and sparse residual calculation. Their `criterion`
  theorem remains conditional on a proof of `prior` for the earlier
  bitmap's complement. The native bitmap alone does not establish
  that premise. No full-body or global bound follows from these sparse
  files alone.

To close a body, supply sound physical certificates for its earlier
bitmap entries and solve the residual ranks in its `remaining` list.
The later bitmap has 240 holes, including the 239 indexed holes and
panel 6/rank 10333, whose existing splice word is now included. The
five splice words are independent of the stage-15 export.

## Reproduction

From the repository root:

```sh
python3 upper/construct23/neighbor-stage/audit.py --check
python3 upper/construct23/neighbor-stage/emit.py --check
PATH=/private/tmp/fto-lean-4.37.1/bin:$PATH \
  upper/construct23/neighbor-stage/check-lean.sh
```

The Lean script expects the repository's Lake dependencies and writes
compiled modules to a fresh temporary directory. Input SHA-256 hashes
and per-body counts are in `report.json`. The two 12,960-byte bitmap
slices are copied from the source's `eight-f/updated.bin` and
`eight-g/union.bin` using the eight-g palette-code index mapping.
Each panel slice contains 1,440 little-endian bytes. The audit checks
partition, monotonicity, physical replay, and rank alignment. It does
not prove the bitmap's origin or soundness in Lean.

## Complete-body timing control

`bench-body3.json` records a serial comparison on the identical complete
Global body-3 ledger. The existing whole-packed proof and a two-slice
proof both passed the kernel. The latter had median wall time 4.11s
versus 5.99s across three runs each. This is one body on one machine.
The two-slice generator is `emit_halves.py`, and `emit_whole.py` wraps
the existing Global generator. Both replay the supplied words in the
native model to determine goal frames. The kernel checks the resulting
words. No search is performed.

```sh
ledger=lower/h200/results/global-reverse3/dense15/body3/family.txt.gz
python3 -B upper/construct23/neighbor-stage/emit_whole.py "$ledger" /private/tmp/NeighborWholeTrial.lean
python3 -B upper/construct23/neighbor-stage/emit_halves.py "$ledger" /private/tmp/NeighborHalfTrial.lean
```

Compile `FixedBodyCriterion` as in `check-lean.sh`, then run each
generated file with `lake env lean -j1` from `lean/` and the temporary
build directory on `LEAN_PATH`. The Global ledgers for bodies 1, 3 and 7
already contain full certificates. These supersede the conditional
sparse criterion for those bodies. The body-6/rank-10333 word is
`63ec7adc9b4bf6a87c74ab4` in `four/splice.tsv`; it is separate from
the indexed 239. The full source ledger, rather than a native bit, must
be replayed before claiming a full family theorem.

`audit_global_full.py --check` links the complete Global ledgers for
panels 1, 3, 4, 5, 7 and 8 to this snapshot and independently replays their
previously outstanding words. It also checks the panel-6/rank-10333
word from `four/splice.tsv` and matches the remaining physical states
to Global's `repair4/left78.tsv`. See `global-full-audit.json` for
ledger hashes. The last two panels have 27 states each, totalling 54.
The full ledgers and supplemental words do not add novelty credit to
Global's existing proofs.

## Slice and shared-bank checks

`bench-slices-body3.json` measures the same full ledger with 1, 2, 4
and 8 slices. Each trial writes an `.olean` and records peak child RSS.
The median times were 5.196, 4.079, 3.916 and 6.418 seconds respectively.
The compiled sizes were 352,616, 497,328, 672,528 and 1,054,696 bytes.
Four slices were fastest on this body. Two slices produced the smaller
compiled certificate among the sliced variants. The whole proof used
the smallest compiled file. The peak RSS medians were approximately
943, 820, 718 and 694 MiB. These are single-machine measurements.

```sh
PATH=/private/tmp/fto-lean-4.37.1/bin:$PATH \
  python3 -B upper/construct23/neighbor-stage/benchmark_slices.py \
  lower/h200/results/global-reverse3/dense15/body3/family.txt.gz /private/tmp/slices.json
```

`BankAction.lean` checks a word's site permutation once and uses
`run_action` to apply it to any physical state. Its `covered` theorem
still requires a full-state equality to a goal frame for every hit.
The eight completed ledgers contain 92,160 distinct literal words,
with no repeated word across bodies. A literal-word cache therefore
has no reuse on this sample. Equivalent actions or symmetry-normalized
banks were not counted. See `bank_overlap.py` and
`bank-overlap-panel8.json` for the exact scope and input hashes.

The more useful reuse in this case is the universal B-tail compression
in `ElevenBlocks.lean`. See `eleven-blocks.md` for the theorem scope,
native head audit, and the remaining cardinality obligation.
