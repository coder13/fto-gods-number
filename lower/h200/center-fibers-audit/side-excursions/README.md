# Short excursions through the opposite selected side

This tests a route grammar for the revised selected-set obligation `T \ O`.
Start with literal selected side-0 palette `z`. Take a nonempty physical
word `p` that puts the opposite side in its selected set `T1`, then a
nonempty physical word `q` that restores the *same literal* `z`. Require
`|p| + |q| <= 4` and require the net 60-site permutation `pq` to be
nonidentity. A solver could then append an arbitrary solution from the
returned state. There is no restriction on intermediate edges, corners or
the original side's colors during the excursion.

The projection is a necessary test for this grammar. A physical state that
changes must have a nonidentity site action. If no such excursion exists
even with edges and corners ignored, no choice of those pieces can rescue
this route. Nonidentity site actions can still fix a particular colored
state, so the reported reachable counts are optimistic.

## Result

For the 24 named representatives, the number of balanced opposite colorings
with no such excursion is

| Slices | Missing colorings per literal palette |
| --- | ---: |
| 0–1 | 81,600 |
| 2–3 | 73,800 |
| 4–5 | 66,384 |
| 6–7 | 19,464 |
| 8–9 | 66,648 |
| 10–11 | 38,208 |
| 12–13 | 59,352 |
| 14–15 | 58,584 |
| 16–17 | 54,144 |
| 18–19 | 49,056 |
| 20–21 | 52,104 |
| 22–23 | 54,384 |

Each opposite coloring has `11,520 * 239,500,800 =
2,759,049,216,000` legal corner/edge combinations in the project's product
census. Thus even the least obstructed named palette has
**53,702,133,940,224,000** fixed-side states outside this route, before the
exception deletion. The B03 orbit removes one state per literal palette in
slice 12, and its representative has no such excursion. Subtracting it
leaves 163,755,089,068,031,999 outside the route in that slice. The full
per-slice cost histograms and adjusted counts are in `result.json`.

This excludes a compulsory short excursion of this precise form as a
universal construction, even with a free, magically solved return state.
It says nothing about routes returning to a *different* selected palette,
using a longer excursion, skipping the excursion, or unrestricted 23/24
distance. In particular it provides no 24-move counterexample. Allowing
`pq` to be the identity makes a mere out-and-back possible and cannot
supply useful physical progress.

## Method and checks

The primary calculation enumerates shortest positive full-site actions
through length 3 for each leg. For each prefix and literal palette it finds
the cheapest compatible suffix other than the inverse prefix. Keeping two
distinct suffix actions suffices because at most one produces identity.
It then pulls every selected opposite palette back through the prefix and
records the minimum total cost. Paired symmetries generate the selected
sets on both sides and preserve the move and goal sets, so one named
representative suffices for each orbit.

An independent raw-word audit enumerates all 256, 4,096 and 65,536 words of
length 2, 3 and 4, respectively, and every interior split. It compares the
complete minimum-cost arrays for all 24 representatives. The program pins
the selected-palette manifest and B03 input hashes. The conversion from
projected colorings to full states uses the existing legal product census.

## Reproduce

From the repository root, with Python assertions enabled

```sh
d=lower/h200/center-fibers-audit/side-excursions
python3 -B "$d/side_excursions.py" > /tmp/fto-side-excursions.json
cmp "$d/result.json" /tmp/fto-side-excursions.json
```
