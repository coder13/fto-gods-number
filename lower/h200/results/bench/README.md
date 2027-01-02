# Depth-23 cost estimate for regular FTO

The target is one body covering 11,520 corner rows including the remaining
two candidate groups. A verified exclusion through 23 for one legal row
would give a lower bound of 24. These timings do not certify an exclusion.

## Measured on Bespin

The first 1,068 receipts' timing lines from the RTX 3050 mixed depth-22
job are in 22.log. The first interval includes setup. The next 1,067
took 2,142.47 seconds for 676,147,627,008 first-filter probes including
all descendant processing and receipt overhead. This gives 315.592
million probes/s. Recompute with the following command from the repo root.

```sh
d=lower/h200/results/bench
python3 -B lower/h200/forecast.py "$d" "$d/22.log"
```

For depth 23 the compact radius-ten build needs 7,323,171,047,424
first probes across the 726 retained openings. This projects to 6.46
hours for a full run at the measured rate, including 42 seconds for
filter startup. This estimate assumes comparable downstream branching.
The pilot and any independent recheck are additional. An early solution
for every row can end the run much earlier.

## H200 scenarios

The radius-eleven build reduces first probes to 566,449,251,840.
The larger reverse build, GPU memory access patterns, and downstream
filter pass rates differ. No H200 measurement of this kernel is available.
Allowing 30 minutes for fixed work including setup, tests and reverse
construction gives these conditional projections.

| Effective rate relative to measured compact run | Total minutes |
|---:|---:|
| 0.5× | 89.8 |
| 1× | 59.9 |
| 2× | 45.0 |
| 4× | 37.5 |
| 8× | 33.7 |

The prior 12.38× measurement was on a different upper-bound sieve.
It is included only for sensitivity in forecast.txt. The 30-minute
allowance is an assumption. With that much time spent the remaining
work would need about 65.6 million first probes/s including the 25%
reserve to fit the 12,600-second campaign gate. The actual gate uses
measured shard times. The wrapper stops after 13,200 seconds plus a
30-second kill grace. Provisioning, transfer, separate verification and
droplet deletion are outside the wrapper.

## Separate capped solution searches

The same 228 axis-symmetric starts were tested with one CPU worker per
limit. The 24 and 25 runs overlapped. Both used entrance depth 12 and
cap 100,000 per side and depth. The 32 run used entrance depth 11.
The machine already held solver data. Wall time includes process startup.
These searches stop at the first acceptable solution or the search cap.

| Limit | Verified hits | Batch seconds | Seconds per input |
|---:|---:|---:|---:|
| 23 | 84 | — | — |
| 24 | 121 | 158.39 | 0.695 |
| 25 | 173 | 71.19 | 0.312 |
| 32 | 228 | 3.31 | 0.015 |

Recheck the solutions from a full repo checkout. The output lists the
inputs still unresolved by that batch.

```sh
d=lower/h200/results/bench
python3 -B lower/h200/axis.py --export | cmp - "$d/axis.in"
python3 -B lower/h200/axis_check.py "$d/axis.in" "$d/axis.tsv"
python3 -B lower/h200/axis_check.py "$d/axis.in" "$d/timing24.tsv" --limit 24
python3 -B lower/h200/axis_check.py "$d/axis.in" "$d/timing25.tsv" --limit 25
python3 -B lower/h200/axis_check.py "$d/axis.in" "$d/ordinary.tsv" --limit 32
```

## Backup search plans

Three positions in backup.in retain the full order-48 symmetry of
their body. A depth-13 entrance probe with cap 3,000,000 at budget 23
returned no solution in 26,172,528 endpoint checks. This is a selection
heuristic only. Two positions share body 21, so one run tests both.
Body 6 is the second choice. For each, the audit requires 726 shards.
The other bodies with order 16 cost about three times as much.

From the full repo with a tested compact engine on an unmetered GPU,
prepare one plan as follows. The input catalogue key, physical scramble
and symmetry are checked before the plan is created.

```sh
u=lower/h200
d=data/lower-gpu/alt21
e=data/lower-gpu/engine-compact
python3 -B "$u/axis_plan.py" "$u/results/bench/backup.in" 21 "$d" --engine "$e" --compact
timeout --kill-after=30s 57600s python3 -B "$u/campaign.py" "$d" --engine "$e" \
  --canonical --local-compact --seconds 57000
```

Use a separate job directory for each body. The campaign considers
all 11,520 corners. The mixed-body Lean theorem does not apply directly
to these alternative bodies.

## Measured compact depth-23 pilot

The 288-shard sample finished without a solution to either remaining
mixed-body candidate orbit. The archived receipts cover only 288 of
16,128 five-turn prefixes. They cannot certify a lower bound.
The steady 287 shards used 713.95 seconds for 225,748,664,064
first-filter probes, or 316.198 million per second.

```sh
d=$(mktemp -d)
tar xzf lower/h200/results/pilot23.tar.gz -C "$d"
python3 -B lower/h200/forecast.py "$d/data/d23" "$d/23.log"
```

The full canonical search starts again from four-turn prefixes. Prior
positive solutions can trigger early termination, but none of the
726 required shards are omitted on the strength of the pilot.
