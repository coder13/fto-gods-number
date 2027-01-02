# Axis body 21

These probes cover unresolved orbits during the depth-22 campaign.
The second field is the orbit size. The remaining fields are the native
corner and noncorner rows. Recheck positive solutions with

```sh
u=lower/h200
d=$u/results/axis21
python3 -B "$u/axis_check.py" "$d/other21.in" "$d/other21.tsv"
```

The capped entrance probe at depth 13 found solutions of 22 and
23 turns. It cannot establish a negative result. The GPU campaign
runs separately and does not depend on these probe solutions.

The second probe (deeper21.in) found a 22-turn solution and a 23-turn
solution. With the partially completed depth-22 search, replay of all
symmetry images left a single unresolved corner. Run the following
from the full repository to check its positive witness.

```sh
u=lower/h200
d=$u/results/axis21
python3 -B "$u/short_witness.py" "$d/singleton.in" "$d/upper24.tsv" --axis 21 --complete
(cd lean && lake build Fto.Lower.Axis21)
```

The Lean file uses the exact native 60-site position in singleton.in,
and a 24-turn solution ending at frame 6. It proves legality and a
distance at most 24. The geometric scramble in scramble24.tsv starts
from the standard frame, so the resulting puzzle can be rotated relative
to the native row. No optimality is assumed.

During or after a run, cross-check its plan against the Lean constants
and geometric model with the commands below, substituting the actual
job directory and binary. This also replays the currently available
receipts and reports any shorter solution for the singleton.

```sh
(cd lean && lake build Fto.Lower.Axis21Pairs)
python3 -B lower/h200/axis21_audit.py data/backup21.22 --engine triple86
```

The Lean statement is conditional on excluding six sets of suffixes.
The independent geometric audit checks the 726 four-turn openings but
does not turn the CUDA run into a kernel proof.

## Final elimination

The compact worker subsequently found a 22-turn solution for the last
singleton. The Lean theorem `Fto.Lower.Axis21.eliminated` replays the
word to frame 7. The complete positive table contains 11,520 starts and
their physical solutions. From the repo root, verify the table with

```sh
u=lower/h200
tmp=$(mktemp)
gzip -dc "$u/results/axis21/all21.tsv.gz" >"$tmp"
base=$(PYTHONPATH="$u" python3 -B -c 'from axis import catalog; print(list(catalog())[21][0])')
python3 -B "$u/union_check.py" "$tmp" --base "$base"
```

The family is no longer a candidate for raising the lower bound to 24.
