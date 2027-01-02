# A40 sustained benchmark and full-proof estimate

## Result

**No finite full-proof runtime is established by the tested accounting.** The
4–5 month estimate is unsupported. A straight-line extrapolation from the
18 completed rounds gives **9.83 months** using measured round time, or
**10.93 months** using the observed wall time including setup and interrupted
work. Neither is a completion forecast. The extrapolation assumes fresh
contributions continue indefinitely, which the edge inventory rules out for
this accounting.

## What ran

The initial pod completed 13 rounds. A replacement completed five more after
a driver initialization error was repaired. Each completed round used 14
lists, including two repeated controls, checked five baseline lists against
the pipeline, and replayed 19 hit files in the independent models. All 18
rounds completed these checks. The reported symbolic volume is a conditional
bound from the construction, not a replay of every represented state.

The 18 rounds took 2,589.72 seconds in total, averaging 143.87 seconds per
round. The two runs' recorded wall time was 2,877.13 seconds, including
setup and interrupted work. This excludes the earlier failed replacement
attempt and local aggregation time. The replacement was stopped deliberately
after the edge inventory audit, and the completed rounds were preserved.
The provider confirmed the benchmark pods and network volume were removed.

## Scoped accounting

The full census is 654,336,112,126,691,174,304 position orbits. With the
original reserved edge ledger excluded, the 18-round globally deduplicated
two-turn calculation credits 66,475,951,202,836,673 classes. The rate is
25.67 trillion classes per measured round-second. The credited volume is
0.01016% of the census. The computation allocates one owner per free edge
class across the base and both extensions. It excludes nonfree edge classes.

The separate 16-round inventory audit found 414,834 free edge classes.
Of these, 8,978 were reserved in the initial ledger and 405,856 were credited
by the audited rounds. No free class remained outside that inventory. The
extension stages increasingly reused classes already allocated elsewhere.
These figures count edge classes, not full states solved. Other research
ledgers were not reconciled.

## Why the extrapolation fails

The selector limits a source list to 32,000,000 tokens. A lane projects each
token to at most one center block. The counting scheme retains at most one
owner for a free edge class, with at most 11,520 corner arrangements per
block. The extension histogram also contains at most 11,520 arrangements per
slice. Consequently even an optimistic ceiling for this specific accounting is

    414,834 × 32,000,000 × 11,520
      = 152,924,405,760,000,000.

The full free-edge capacity is

    414,834 × 369,600² × 11,520
      = 652,815,937,260,748,800,000.

Thus this accounting can credit at most 0.02343% of free-edge capacity,
even if every free edge receives the largest permitted source. This ceiling
is a limitation of the one-owner accounting and the tested source cap. It
does not rule out distinct full states on the same edge, or a different
proof method. A full proof also needs the nonfree cases and any residual gaps.

The next meaningful experiment is to transport repeated-edge contributions
to a common frame and compare their center and corner coordinates, charging
each full state once. The available data do not establish the coverage or
runtime of that finer accounting.

## Reproduce

- [Final scoped estimate](a40-sustained-estimate.json)
- [Exact edge inventory audit](inventory-audit-16.json)
- [Combined completed records](combined.json.gz)
- [18-round source results](results.json.gz) and [initial results](../a40-sustained/results.json.gz)
- [Inventory audit script](../a40-sustained/audit_inventory.py)
- [Scoped estimate script](../a40-sustained/summarize_audited.py)
- [Extension counting script](../a40-sustained/audit_extension_count.py)
- [Resource receipt, selected fields](run-receipt.json)

From the repository root, run

    python3 a40-sustained/audit_inventory.py --extra a40-extended/extra-final.json.gz --output /tmp/fto-inventory.json
    python3 a40-sustained/summarize_audited.py --input a40-extended/combined.json.gz --output /tmp/fto-estimate.json

The saved inventory audit covers the first 16 rounds. Running the first
command covers all 18. The scripts use the frozen model and symmetry actions
in a40-sustained. Aggregation takes several minutes on the local CPU and does
not require a GPU.

## Repeated-edge follow-up

Two CPU-only tests subsequently showed that repeated edges can hold distinct
states. The first pair added 13,078,705 distinct states relative to its
first list. A held-out pair added 13,380,085. All generated tokens passed
scalar replay, and deterministic samples passed independent 60/72-sticker
replay. These results are scoped to each pair and do not establish global
novelty or a full-proof runtime. See the
[repeated-edge report](../a40-sustained/REPEATED-EDGE.md) for costs, limitations,
and the next bounded test.
