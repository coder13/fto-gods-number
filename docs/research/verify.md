# Verify the research

[Guide](README.md) · [Results and scope](experiments.md) · [Native engine](../../native/README.md)

Start at the repository root. Use Python 3.10 or newer with assertions enabled. The read-only checks below need no package installation, cloud account or GPU. They check saved evidence. Repeating the underlying exhaustive searches is a separate task.

## The lower bound of 23

The [release](../../lower/proof23/FTO-23-proof.zip) contains the original manifest, model, CPU and GPU evidence, independent verifier and Lean project. Use a fresh checkout with no existing `data/FTO-23/` folder.

```sh
python3 -m zipfile -e lower/proof23/FTO-23-proof.zip data
(cd data/FTO-23 && python3 -B verify.py)
```

Expect 1,639 listed files and a final PASS for the recorded evidence. The verifier runs Python checks and does not run the packaged native binaries. The two implementations agree on the four uncovered rows through 22. Check [the argument](../../lower/proof23/argument.md) for the completeness assumptions. The [release instructions](../../lower/proof23/README.md) apply inside the extracted directory.

## The upper bound of 32

```sh
python3 -B upper/reconcile32.py
python3 -B upper/stickers32.py
```

Look for 766 blocks and 110,361 distinct starts. These checks reconcile the census and replay the exceptional solutions in sticker geometry. The [full procedure](../../upper/REPRODUCE.md#checking-the-final-32-turn-result) includes the remaining external computations. The [Lean statement](../../lean/Fto/Run32.lean) records their role. The original manifest is tied to a historical source revision. The [pinned audit](../review/audit/pinned32.log) and [later comparison](../review/audit/checksums32.log) document the distinction.

## The search for 23

| Command from the root | What to expect |
| --- | --- |
| `python3 -B docs/road-to-23/block.py` | Two entries cover a block of 933,120. |
| `python3 -B docs/road-to-23/check.py` | 11,516 rows within 22 after symmetry, four remaining. Rebuilds the timing calculations. |
| `python3 -B docs/review/check_results.py` | Checks the six-run length table and replays the four repaired families. Full six-run word replay requires the [optional ledger](data.md). The combined panel gives 30,245 / 160,570 / 464,410 at 21 / 22 / 23. The 192 subset gives 64 / 123 / 192. |
| `python3 -B docs/review/followup/uniform_center_floor.py lower/h200/overnight-guided-two-run/return-transports` | Rebuilds the 6,016,896 named targets in 10,476 orbits using the ten recorded eligible representatives. The native eligibility census remains a premise. |

### The B03 decision and bypass

```sh
base=lower/h200/center-fibers-audit
python3 -B "$base/boundary-b/final_audit.py" "$base/boundary-b/decision"
python3 -B docs/review/followup/B03_receipts.py "$base/boundary-b"
(cd "$base/coordinator-b03-patch" && python3 -B verify.py)
```

The first two commands audit receipt accounting. Neither reimplements the full search. The third checks the 23-turn word, 576 transports, 225 actions, six representative losses and 3,456 bypasses. The [Lean classification](../../upper/construct23/B03Classification.md) separates these finite facts from the universal premises. An archived run command containing `--execute` can start a new search. It is unnecessary for replay.

### Recount the two catalogues on one centre pair

```sh
(cd docs/review && python3 -B followup/projected_pack.py && python3 -B followup/projected_fiber12.py)
```

The first step needs C++17 and regenerates a local 8.6 MB index. The second regenerates [a small JSON report](../review/followup/projected-fiber12.json). Expect 7,219 blocks of 81, including all 162 pinned hits. See [the reconstruction](../review/followup/PROJECTED_PACK.md) for the distinction between sticker replay of each state and independent dual replay of selected witnesses.

## Which assumptions remain?

- A legal scramble and a replayed word establish an upper bound for one position. Exact distance also needs exclusion of every shorter word in every allowed goal frame.
- A complete negative search needs the full partition, all receipts and the justification for every pruning and symmetry rule. One missing shard leaves an unknown.
- A [Lean build](../../lean/README.md) checks the theorems it imports. The lower-bound release has a separate Lean project. Many studies in `upper/construct23/` and `lower/h200/` have their own build instructions. Inspect the assumptions of each theorem before using it.
- Some historical scripts expect large generated tables or independent experiment workspaces. See the [local data guide](data.md) for the default checks and optional replays. For the original search recipes see [review reproduction](../review/REPRODUCE.md) and [native workflows](../workflows.md).
