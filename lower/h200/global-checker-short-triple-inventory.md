# Short-triple extension of the 15-source inventory

The pinned sources are the 15 entrances in
`upper/construct23/ProjectedPalette.lean`, in the decoded frame of slice 12.
The candidate starts at any source, performs a contiguous alternating
three-run segment with middle cost at most 2 and outer costs summing to at
most 5, then performs any B-only word. The common five-turn access is
charged. This is a restricted transfer family.

## Exact containment

All moves preserve the two 12-site center sets. In the decoded frame,
all 15 sources agree on the selected 12 readings. Every B generator
preserves those readings. The selector and inverse access word pull the
literal slice-12 readings back bijectively to those 12 sites. Thus a
candidate can reach the selected slice after its B suffix exactly when
the triple preserves the decoded readings.

Enumerating the shortest full-site actions of each run gives 7,060,480
priced tuples in both orientations. The native enumeration retains 16
tuples, representing 8 full-site actions. An independent inverse-color
join agrees on the actions and their cheapest represented words. The
following full 60-site identities hold.

| Triple | Equal B turn |
|---|---|
| 078 | 7 |
| 0f8 | f |
| 169 | 6 |
| 1e9 | e |
| 23a | 3 |
| 2ba | b |
| 54d | 4 |
| 5cd | c |

Hex digits denote move indices. Each triple costs three turns and its
equal B turn costs one. For any B suffix v and source s, the replacement
B turn followed by v reaches exactly the same full colored state. Its
charged cost is at most 5 + source cost + 1 + |v|, compared with
5 + source cost + 3 + |v| for these represented triples. The baseline
uses the shortest B-action prices, so no candidate can improve a
baseline price. More expensive spellings of the same actions do not
change this conclusion.

## Union and residual

The 15 source signatures, formed from the correlated site pairs in
`ProjectedDouble.lean`, are distinct and B-invariant. Each B orbit
has 933,120 distinct full states. The 11,520 corner actions are free
and the 81 edge trits distinguish the remaining actions. The native
B distance table has diameter 11. The access and selector are
bijections on full states.

| Budget | Baseline | Added distinct | Price improvements | Union |
|---|---:|---:|---:|---:|
| 21 | 13,996,800 | 0 | 0 | 13,996,800 |
| 23 | 13,996,800 | 0 | 0 | 13,996,800 |

Under the legal-product census of 1,019,744,590,233,600,000 states
in the named slice, the remaining count is
1,019,744,590,219,603,200 at either budget. This is the complement
of this inventory alone. It does not subtract other historical
certificates or symmetry images, and it is not a distance lower bound.

The containment works for any starting state with the same decoded
readings. It does not cover an arbitrary prefix that changes the
readings before the forced triple, or an arbitrary suffix after it.
In particular, the general short-triple recognition theorem allows
both and remains open as a supply mechanism.

## Reproduce

From `lower/h200` run

    python3 -B global_checker_short_triple_inventory.py

This uses a C++17 compiler for the bounded tuple enumeration and a
separate Python inverse-color join. The recorded local run took about
3.5 seconds including compilation, B prices, and checks. The output
is `results/global-checker-short-triple-inventory.json`. The native
checks have no new Lean theorem attached. The pinned 15-orbit
certificate and the short-triple recognition theorem have separate
Lean proofs.
