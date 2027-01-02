# Priced trit schedules on a fixed body

The native check is `python3 -B global_checker_schedule_capacity.py` from
`lower/h200`. It rebuilds both board distance tables and enumerates the
balanced center-coloring orbits. Results are in
`results/global-checker-schedule-capacity.json`.

A schedule specifies the goal frame, initial board, exact shortest
subgroup price and trit of every nonempty alternating run. It leaves
the core action within each run free. We fix the target edges and both
center colorings, and allow all legal corner configurations. The bound
counts possible corner outputs before checking the target edges or
deduplicating, so it is an upper bound on coverage.

For a board and price d, let m[d] be the largest number of core
actions at a single trit and exact price d. The native tables give
1, 1, 2, 6, 48, 147, 720, 2778, 6107, 2586, 97, 1 at prices 0–11.
The opposite-center action of each core is faithful. Enumerating all
369,600 balanced colorings by core orbits gives maximum stabilizer
18 on each side.

For each side fix all core choices except one, and also fix the
opposite-side choices except one. A remaining core must carry a
specified intermediate balanced coloring to a specified coloring.
The transporter is empty or a coset of a stabilizer, so at most
18 choices survive. Choices on opposite boards affect disjoint
center sets once trits are fixed. Thus for each board's list of
prices, multiply its m[d] factors, replacing the largest factor
by min(m[d],18). Multiply the two board bounds. This argument
does not assume the maximizing core choices actually reach the
specified edge or corner.

Maximizing over price profiles of total cost at most 21 yields

| Runs | Maximum center-compatible choices per schedule | Necessary schedules for one full body |
|---:|---:|---:|
| 17 | 36 | 320 |
| 18 | 18 | 640 |
| 19 | 6 | 1920 |
| 20 | 2 | 5760 |
| 21 | 1 | 11520 |

The last column is a necessary count when using only schedules of
that run count. For a mixture of 17–21 runs, at least 320 schedules
are necessary. Schedules include frame and initial board, so no
extra factor for frames is applied. An individual schedule can
serve other bodies, and this does not give a total global bound on
a generator with many schedules. The 8–16-run cases are not vetoed
by this result. It supplies no new solved states and is a native
finite computation, not a Lean proof of the tables or global
coverage. The B03 joint-exception gate remains separate.

## The hard-region schedule gate

The frozen joint-exception bound supplies at least
324,832,690,475,425,998 states in each named slice of `T \ O`
outside both the ≤7-run and ≤16-head/one-terminal-run catalogues.
A ≤21 solution for any such state must have ≥8 runs, head price ≥17
and final-run price ≤4. The input hash is recorded in the JSON.

For a fixed schedule, every run has a specified trit and exact price.
The trit fixes the labelled edge action. A choice of core for each
run determines one full state. For a named slice, the target coloring
on its selected side is fixed. Only one board's core choices act on
that side. With all other choices fixed, the remaining choice has
at most the stabilizer bound 18. The program maximizes the resulting
product bound over all price profiles and both board orders, with
no restriction on trit values or edges.

The maximum is **24,883,200** possible states per schedule.
An independent price-only recurrence, ignoring center constraints,
gives the same upper bound. One maximizing price profile is
`1,6,1,6,1,1,1,4`, with the selected side on the board
whose cores have price 1 in that profile. This is a maximizer of
the bound, with no claim that its core choices give that many
distinct legal states of a named slice.

Consequently, a construction that explicitly lists priced trit
schedules and permits all matching cores needs at least
**13,054,297,296 schedules per named slice** to cover the hard
region. The bound includes all goal frames and both initial boards
in the schedule identity. Schedules can serve multiple slices, so
these counts cannot be added across slices without a further
disjointness argument. A parameterized generator can still represent
many schedules compactly. It must prove reach and count the actual
union on `T \ O` with charged prices. No new state is solved by
this calculation.

## Prices chosen after trits

A more flexible schedule fixes only frame, starting board and the trit
of each run. It may choose any core prices with head ≥17 and total ≤21.
For each price profile the previous center-transporter argument bounds
the number of full states. Sum these bounds over all price profiles.
The program computes the sum by dynamic programming over total price
and the largest constrained-board factor.

The largest price-sum upper bound for 8–21 runs is 74,808,236,085.
A trit schedule fixes its edge action, however. In one named slice,
at a fixed edge there are at most 369,600 opposite center colorings
and 11,520 corner configurations. This caps the schedule at
4,257,792,000 states. Hence the hard-region lower bound requires at
least **76,291,348 price-flexible trit schedules per named slice**.
The bound includes both starting boards and all frames in the
schedule identity. For schedules with exactly 11 runs, the
price-sum upper bound is 3,669,914,786, giving a slightly stronger
conditional gate. Higher-run rows are in the JSON.

These are necessary catalogue sizes, not a restriction on the number
of schedules a compact symbolic generator can represent. No new
physical coverage is supplied by these upper bounds.

## Free active transporter

The five-free-trit price-only bound can be tightened for eight runs.
There are four runs on each board. With five free trits, at least one
free run has its core acting on the selected center side. Choose one
such run from the template. Condition on its trit and on all other
actions. The selected center palette at the end is fixed. The possible
cores of the chosen run form a subset of a transporter of size at most
18, by the balanced-coloring stabilizer census above.

Write `n[t,d]` for the number of core actions of price `d` at trit
`t`, with the zero-price action excluded. Let `H[d] = sum_t n[t,d]`
and `Q[d] = sum_t min(18,n[t,d])`. The chosen run uses `Q`, the
other four free runs use `H`, and the three fixed runs use their
respective `n[t,*]`. Sum product coefficients through degree 21.
The code maximizes over the multisets of three fixed price types.
It verifies the two boards have the same multiset of types. This gives
at most **771,134,264,190,323,712** full-action tuples at eight runs.

At nine runs the free active run need not exist. Ignoring center
matching gives **174,059,054,347,076,608** tuples using five free
polynomials and four fixed types. For ten through 21 runs the previous
price-wise bound is at most **88,083,300,171,157,504**. Any template
with fewer than five free positions is contained in one obtained by
freeing additional positions.

Thus a single designated-side template with at least eight runs and
at most five free trits cannot cover a whole named slice minus B03.
At least **248,610,326,043,276,287** states remain outside its supply.
This is a bound for one template, not for the union of templates or
the unrestricted move language. The hard-region lower bound is smaller
than the eight-run upper, so the test does not establish that two
templates are necessary for that hard region alone. No new states are
certified. The transporter census and price tables are native inputs.
Run `python3 -B global_checker_free_center_capacity.py` from
`lower/h200` to reproduce the bound and its input hashes.

## Terminal trit determined by the target

Consider the hard region and a template whose final run is on the
selected center side and has a free trit. At most four earlier trits
are free. The trits on this board act as independent 3-cycles on its
four face triples. The core of the final run fixes this center side.

For target palette y, the trit stabilizer has size s = 3^m, where m
is the number of monochromatic face triples. Fix all earlier actions.
The final trit must carry the resulting palette to y. Its choices are
empty or a coset of the stabilizer, hence at most s. For price d,
let Q_s[d] be the sum of the s largest counts n[t,d] over trits.
The number of possible final full actions is at most Q_s[d].
This bound does not assume the same trits maximize every price.

Let H[d] be the sum of n[t,d] over trits and M[d] the maximum.
For k runs, pad the prefix to four free positions. The prefix action
count is bounded by H(x)^4 M(x)^(k-5), excluding price zero.
Sum its coefficients at head prices c = 17,...,20 multiplied by
the sum of Q_s[d] for 1 ≤ d ≤ min(4,21-c). This counts all action
tuples satisfying the necessary hard-region price gate.

The 24 frozen palettes have 22 stabilizers of size 1 and two of
size 3. Maximizing over k = 8,...,21 gives the following upper bounds,
both at eight runs.

| Trit stabilizer | States per template, upper | Templates needed for hard region |
|---:|---:|---:|
| 1 | 106,078,801,865,363,072 | 4 |
| 3 | 310,516,894,250,642,304 | 2 |

The hard region contains at least 324,832,690,475,425,998 states
per named slice. Thus no single such template covers it. The result
does not veto multiple templates, a fixed final trit, a final run on
the other board, or other word languages. It does not certify any
new states. The trit action and price tables and the hard-region
census are native premises. Run
`python3 -B global_checker_terminal_trit_capacity.py` from
`lower/h200` for the palette-by-palette check and input hashes.

## Terminal core on the opposite board

When the final run is on the opposite board, its core acts on the
selected center side and its trit fixes that side. The target palette
therefore constrains the core to a coset of its stabilizer under the
11,520-element core group. This is independent of the final trit.

For every target palette, enumerate its actual core stabilizer H and
the cosets gH. For each price d, Q[d] is the maximum, over cosets, of
the number of full actions of price d with core in that coset. The
program checks the coset orientation by directly recovering the
transporters of three planted source palettes per target.

The same prefix and terminal price gate as above gives a maximum
of **84,146,041,179,671,808** states over all 24 palettes. Individual
bounds range from **80,554,569,913,470,208** to that maximum.
The target core stabilizers have sizes 1, 2, 4 or 6. In combination
with the previous terminal-trit bound, no single template with at
least eight runs, at most five free trits, and a free final trit
can cover the hard region, whichever board is final. The condition
on the last trit matters. Fixed final trits and unions of templates
remain open.

Run `python3 -B global_checker_terminal_core_capacity.py` from
`lower/h200` to reproduce the native coset and price checks.
