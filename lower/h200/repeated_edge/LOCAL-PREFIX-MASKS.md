# Batched partial prefix transfers

The four frozen source rows 14, 199, 455 and 659 were selected by
spreading indices across the 114-family inventory. Each of the 224 ordered
two-turn entrances is screened using the existing three-turn prefix rewrite
and the full-site radius-four ball. A set bit denotes an uncovered source
corner index. These masks describe conditional transfers only.

The batched screen groups identical source prefixes and witness lengths.
It uses inverse permutations for byte translation and caches exact rewrites.
The pooling experiment transports uncovered indices under every action
mapping a moved body to its canonical representative. It includes stabilizer
alignments. Different canonical targets may overlap as raw positions.

The 896 masks took 0.553 seconds after 0.279 seconds of setup in the
recorded run. The reference early-exit full-family test took 1.059 seconds
and answers a weaker question. Eight complete masks matched the reference
and 36 sampled transferred solutions passed both models. Timing is local
CPU timing and includes neither global union nor a GPU scan.

Pooling yielded 667 canonical targets, 13 with more slots than their best
single alignment and 3,809 additional per-target slots. Two targets were
complete. All 23,040 solutions for those two passed dual replay, and both
bodies already occur in the checked prior inventory. The result therefore
adds no new complete family. The prior-inventory check is limited to the
sources, global-return-completed and seams-additional. No global unique
position credit or completion forecast follows from the slot count.

Run the following from the repository root.

```sh
python3 -B lower/h200/repeated_edge/prefix_mask_audit.py
python3 -B lower/h200/repeated_edge/prefix_mask_pool.py
python3 -B lower/h200/repeated_edge/prefix_mask_materialize.py /private/tmp/fto-prefix-replay-new
```

The last command writes reproducible compressed ledgers and checks them with
both models. Its all-in runtime was 103 seconds, including pooling and replay.
This is a local research result and has no new kernel-checked global theorem.
