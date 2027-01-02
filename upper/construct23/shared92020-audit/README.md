# Frozen shared180 replay at 92,020

The input is coordinator replay-92020.tsv, SHA-256
`24f9718c2e58044b4be5de03159e270590c42a8a5984e337c0fd58fa37b2fb55`.
The eight bodies are the four closure bodies followed by the four ordinary
bodies in the frozen benchmark. Counts are fixed-frame corner ranks, with
11,520 per body. They are not full-puzzle symmetry classes.

| Task | Replayed ≤23 | Missing |
|---:|---:|---:|
| 0 | 11,520 | 0 |
| 1 | 11,515 | 5 |
| 2 | 11,518 | 2 |
| 3 | 11,481 | 39 |
| 4 | 11,515 | 5 |
| 5 | 11,490 | 30 |
| 6 | 11,496 | 24 |
| 7 | 11,485 | 35 |
| Total | 92,020 | 140 |

Every word was replayed in the native model, with geometric checks at
ranks divisible by 251. The copied proof0/Family.lean is the supplied
complete first-body proof. Its packed goals and 23 move columns match all
11,520 replayed words and its source hash matches result.json. The
coordinator checked the large proof; this audit did not re-elaborate it.

Masks.lean proves exact partition and interval-plan equality. Glue.lean
proves the residual equivalence given a list of physically checked
RangeBatch objects with the indicated plan. Those lists have not all
been kernel checked. A range plan alone provides no physical coverage.
The four-body earlier snapshot remains in ../closure180-audit.

## Reproduction

From the repository root, run

```sh
python3 upper/construct23/shared92020_residual.py upper/construct23/shared92020-audit/words.tsv.gz
python3 upper/construct23/emit_shared92020.py --masks
python3 upper/construct23/audit_shared92020_proof0.py
```

The generator accepts the pinned uncompressed or gzip replay. To emit one
physical chunk, use `--chunk N --out /path/to/Chunk.lean`. The plan includes
all eight bodies. Each emitted chunk imports FixedBodyCriterion and must
be individually checked. Emission is not verification. No global proof or
novel symmetry count follows from this snapshot.

`holes.tsv` exports the 140 residual full physical states with SHA-256 IDs.
`export_shared92020_holes.py` checks reachability by transferring from a
replayed reference in the same body using corner-only tree paths. These
paths establish legality in the native model and carry no 23-turn bound.
The exported file SHA-256 is
`796c97368f812138b106da729486478bcd217e87c87fa56016519cc3121ed311`.

## Comparing a later trial

```sh
python3 upper/construct23/compare_shared92020.py trial.tsv --out /private/tmp/shared-trial-audit --lean
```

The trial uses the same task/rank/goal/word/source columns as the frozen
replay. The checker reports exact before/after counts, overlaps, invalid
rows and remaining holes. New words are native-replayed, with geometric
sampling every 251 new words by default. The optional Lean files are
sources for independent checking and are not marked kernel-verified by
this command. Counts apply to these eight fixed-frame bodies only.
