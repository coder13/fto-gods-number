# Outer moves and inverse scrambles

The single pilot appends move 0 to the canonical outer edge path for 64
sampled distance-nine edges. The fan pilot instead fixes eight target edges
and unions all 16 last moves before comparing against the baseline. Both use
the same hash-selected B centres and compare full centre/corner states against
the frozen A + all B + K bank. Distinct target edges are disjoint.

The inverse pilot inverts actual K+W+u scramble sequences. It does not assume
that taking inverses is well-defined on coloured states. It computes the full
60-site action, removes the canonical outer path for the inverse edge, and
compares with the old fibre. It deduplicates physical centre/corner states
within each edge. Each pilot checks 64 examples with both physical models.

All counts are fixed-frame and scoped to selected edges and centres. Different
pilots can overlap. None establishes global novelty or a global bound.

Run the corresponding global_checker_outer_move.py,
global_checker_outer_fan.py or global_checker_inverse_region.py with
--centers, --shards, --codec, --edge-cache and a fresh --output. The nested
factor and corner codec experiment documentation describes these inputs.

## Capacity with arbitrary trailing moves

For the frozen architecture with a middle of length at most 16, let F(b)
bound the number of fixed-frame states produced with total budget b.
It is the convolution of the edge, middle, and corner histograms, plus the
separate center-bank convolution. Appending at most s unrestricted moves
gives the upper bound sum(j=0..s) 16^j F(23-j). For each j there are at
most 16^j endings and every prefix lies in the corresponding bounded set.
This counts duplicates freely.

With one ending move the bound is 91,727,315,559,564,506,606 states,
or at most 14.018% of the full symmetry-class census. With two moves it
is 348,032,618,166,024,886,254, or at most 53.189%. Three moves gives a
vacuous bound. These percentages compare a fixed-frame state count with
the number of full symmetry classes, without dividing by the symmetry
group. This excludes only the specified architecture even after symmetry
closure. It says nothing about unrestricted three-move endings or global
diameter.

The histogram interpretation remains a native computational input.
TrailingCapacity.lean checks the frozen arithmetic. Reproduce with
`python3 -B lower/h200/global_checker_trailing_capacity.py --output NEW.json`.

## Symmetry-aware capacity

The solved-fixing subgroup H of the paired actions has order 48. The
native audit checks subgroup closure, labelled move conjugation and
cost-preserving closure (or improvement) of the 225-state corner bank.
It enumerates the even edges fixed by nonidentity H elements through
cycle conjugacy. Their union contains 151,968 edges in 6,550 H-orbits.
The fixed-point sum agrees with Burnside's orbit count.

Choose a shortest outer path for each representative of an H-edge orbit.
Transport it to the other edges, retaining all transports through the
representative's stabilizer. Free orbits need one path per edge. At the
representative of a nonfree orbit there are at most |Stab(e)| choices.
Every H-orbit of constructed outputs has a representative constructed over
one source-edge orbit representative, since moves conjugate and the corner
bank is cost-closed. Thus the appropriate source weight at distance d is
the number of free edge orbits plus the sum of stabilizer sizes of the
nonfree orbits at d. The script computes these weights.

Convolve the weights with the ≤16 middle-pair histogram and corner costs,
then with unrestricted trailing words. The separate center-bank term is
bounded by 48 times its raw convolution, allowing all H-transports of
one path per edge. This is an upper bound on H-orbits and hence on full
symmetry classes represented. No quotient by 576 is assumed.

With at most five arbitrary trailing moves the bound is
343,214,837,636,039,824,116 classes, or 52.452376% of the full class census.
With six it becomes vacuous. The bound depends on the equivariant outer-path
selection described here, the native census and the frozen middle and corner
banks. It does not exclude other path choices or unrestricted solutions.
Arithmetic is checked in EquivariantCapacity.lean.

Reproduce using
`python3 -B lower/h200/global_checker_equivariant_capacity.py --edge-cache EDGE.bin --output NEW.json`.

## Multiple shortest outer paths

The geodesic pilot unions up to 32 shortest paths for each of the same eight
distance-nine target edges. It compares against the same frozen A + B + K
baseline on 175 selected source centres. The 42,175 extra fixed-frame states
and 23 cost improvements are scoped to this slice. All 64 sampled witnesses
passed both physical replays. This pilot overlaps earlier pilots.

## Labelled tail actions

A tail can be replaced by a shortest word realizing the same permutation of
all 60 labelled sites. This is valid after any prefix. The native enumerator
checks the local normalization identities, enumerates trace-normal words
through length six, and sorts full permutations by their minimum length.
Its radius-three counts agree with unpruned BFS. The resulting distance
counts are 1, 16, 208, 2,688, 34,752, 448,336, and 5,772,408.

Using these counts instead of 16^j in the symmetry-aware bound gives
160,823,818,189,276,370,548 classes at five trailing moves, or 24.578167%
of the full census. Six moves gives 712,987,495,472,871,387,220, a vacuous
bound. The result is conditional on the same equivariant path selection
and native inputs as the preceding section. Tail equality is equality of
labelled permutations, which makes replacement safe in arbitrary contexts.
The arithmetic is checked in TailActionCapacity.lean.

Reproduce using
`python3 -B lower/h200/global_checker_tail_actions.py --output NEW.json`.

## Balanced middle seams

A middle scramble fixing edges can first be replaced by a shortest labelled
60-site action. Among its splits (x\,\mathrm{inverse}(y)) with
\(|x|=\lceil r/2\rceil\), \(|y|=\lfloor r/2\rfloor\), choose the
lexicographically least pair, using face-first move order. Both halves are
locally trace-normal. Their edge endpoints agree. At an even, nonzero
length the seam cannot have the same face on both sides, since the two turns
combine into at most one. If opposite faces commute, the face on the left
must be the smaller one, or swapping gives a lexicographically smaller
first half. This argument uses labelled-action equality in all contexts.

Let (n_f) count the trace-normal halves at a given edge endpoint that end
on face (f), and let (n=\sum_f n_f). For equal half depths the forbidden
pairs include \(\sum_f n_f^2\) and one ordering of each opposite-face
cross product. There are four opposite pairs. Their combined loss is at
least \(3n^2/16\), by the two-variable square inequality for each pair
and the four-variable square inequality on their sums. Thus if the raw
balanced pair count is H, at most floor(13 H / 16) pairs are needed at
each positive even length. Odd lengths retain the raw balanced count.
The native program counts the balanced pairs without enumerating pairs.
BalancedCapacity.lean checks the arithmetic inequalities and frozen totals.

The resulting symmetry-aware upper bound with six arbitrary trailing moves
is 379,233,650,157,866,764,528 full classes, or 57.957011% of the census.
Seven moves is the first not ruled out by this bound. The tail action
census through six is native; seven may use the looser trace-word count
75,091,968. The symmetry and scope restrictions above still apply.
No unrestricted distance bound follows.

Recompute with
`python3 -B lower/h200/global_checker_balanced_capacity.py --recompute --output NEW.json`.
