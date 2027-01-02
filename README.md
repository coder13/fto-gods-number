# How many turns does the Face-Turning Octahedron need?

**At least 23. At most 32.** The exact answer for regular FTO is open. This repository collects the computer-assisted arguments for both bounds and our attempts to close the gap.

God’s number is the length of a shortest solution for the hardest legal scramble. Each turn of an outer face by 120° in either direction costs one move. Rotating the entire puzzle is free. Centres of the same colour are interchangeable.

**[Research guide](docs/research/README.md)** · [Experiments and results](docs/research/experiments.md) · [Open problems](docs/research/open.md) · [Verify the evidence](docs/research/verify.md) · [Browse all reports](docs/research/catalogue.md)

## Try a hard position

Start solved and apply this scramble from left to right. A prime reverses a turn. `BR` and `BL` each name one face.

```text
BL' B U R U BL BR L BL L B R' U B D BL L U' F D' L BL U
```

Reading the moves backwards and inverting each one gives a 23-turn solution. The hard part is showing that **every path of 22 turns or fewer fails**, even if it ends at a rotated solved position. The [two scrambles](lower/proof23/RESULT.md), [exclusion argument](lower/proof23/argument.md) and [replay package](lower/proof23/) document how the CPU and GPU searches agreed.

The opposite bound asks a different question. Can we guarantee a solution for **every** legal position? The [32-turn proof](upper/FTO-32.md) combines a published result for a simpler puzzle with a finite computation. The [Lean theorem](lean/Fto/Run32.lean) spells out the external assumptions. See the [case analysis](upper/STATUS.md) and [final census](upper/results/run32/reconcile-final.log).

## Could the answer be 23?

We are trying to prove that every position has a solution within 23 turns. A single legal position with a verified exclusion through 23 would disprove that conjecture.

One promising shortcut reserves two turns to enter a smaller collection of positions, then allows 21 turns to finish. We found a selected position called **B03** that the exhaustive native search excludes through 21. We removed its entire symmetry class and found short solutions for **all 3,456 starts** that lost their last entrance. The [repair](docs/review/followup/B03_PATCH.md) shows how to handle one exception. Covering the remaining positions, and handling exceptions that interact, are open problems.

[The road to 23](docs/road-to-23/README.md) explains how two scrambles can certify 933,120 positions together. The [research chronology](docs/GOD-NUMBER-RESEARCH-CHRONOLOGY.md) follows the later tests of overlap and cost. No reliable completion time is known.

## Get the research without the bulk data

Use a shallow clone to skip historical experiment datasets. The [data guide](docs/research/data.md) explains the optional inputs and their checksums.

```sh
git clone --depth 1 https://github.com/coder13/fto-gods-number.git
```

## Check a result in minutes

From the repository root with Python 3.10 or newer, run any of these independent checks. They use the standard library and require no GPU.

```sh
python3 -B docs/road-to-23/block.py
python3 -B docs/road-to-23/check.py
python3 -B docs/review/check_results.py
```

They check a complete block, rebuild the published timing calculations and replay a frozen set of solution witnesses. The [verification guide](docs/research/verify.md) explains the limits of each check, including how to verify the archived lower bound.

## Repository map

| Directory | Start here |
| --- | --- |
| [docs](docs/README.md) | Research, experiment index, history and worker instructions |
| [lower](lower/README.md) | Hard positions, exhaustive exclusions, shared search and family experiments |
| [upper](upper/README.md) | The 32-turn argument, shorter constructions and the [23-turn experiments](upper/construct23/) |
| [lean](lean/README.md) | Formal model, theorems and certificate replay |
| [native](native/README.md) | C++17 and CUDA engine, tools, worker and build scripts |
| [tests](tests/) | Native tests, cases and fixtures |
| [data](data/) | Local generated tables and scratch data, ignored by Git |

For a first contribution, choose a [deciding experiment](docs/research/open.md) and read its previous attempts. The [project ledger](spec.md) preserves the engineering milestones. [Agent instructions](agents.md) explain how to record new evidence.
