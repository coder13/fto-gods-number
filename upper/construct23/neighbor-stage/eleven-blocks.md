# Eleven B blocks

`../ElevenBlocks.lean` uses the existing
`CheckerSideSwap.eleven_native` theorem. It compresses any B-only tail
to at most 11 turns with the same action on bounded physical states.
For a solved-frame start and a head of at most 12 turns, reversing
the head and compressed tail gives a solution within 23. This works
for every physical state in each of the 11 specified B orbits.
No per-state replay is required by this theorem.

The concrete heads and starting frames are taken from the 11 rows of
the native `motif/verified11.log` (excluding its summary). Lean checks
their length bounds. Membership is expressed as existence of a B
word from the exact head endpoint. The native census establishes the
claimed size and disjointness separately. This Lean file does not
prove the 10,264,320 cardinality or the disjointness claim.

```sh
PATH=/private/tmp/fto-lean-4.37.1/bin:$PATH \
  upper/construct23/neighbor-stage/check-eleven.sh
```

The existing B diameter theorem subsumes the coverage step.
A formal count still requires a proof of orbit cardinality and
pairwise disjointness in the same physical frame. Native distinct
edge sets in the source's `sym.py` are evidence for that obligation,
with the site-action conventions and stabilizers included.

`audit_heads.py` checks the 11 heads against their native source
witnesses, verifies the full labelled action and replays their physical
endpoints in both models. The pinned source rows are in
`input/motif-heads.tsv`. This audit does not enumerate B orbits.

The native source's 11-block count is 10,264,320 fixed-frame states.
The separately reported 3-head `seed-block-187.zip` remains a native
certificate in the coordinator's report. No Lean verification or
additional global coverage is claimed for that archive here.
