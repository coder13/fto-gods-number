# Costed arrival unions

`ArrivalUnion.lean` defines an arrival word and an enabled correction bank
per arrival. `emit i k` runs the correction followed by the arrival from the
solved state. `hit n i s` requires an enabled correction, actual concatenated
length at most `n`, and equality of the complete endpoint to `s`.

For a common checkerboard key, provide `key : State → B`, `b : B` and
`∀ i k, enabled i k → key (emit i k) = b`. `hit_in_block` then establishes
membership in the block. The exact complement of the constructed union is
`missing n s`. `legal_block_complete_iff` states the remaining obligation
over legal states of the block. `owner_exists` and `owner_unique` assign
each hit to the first arrival, even when arrivals overlap. `overlap_iff`
requires two costed full-state witnesses. `fresh_union` accounts for an
existing inventory without granting duplicate credit. A reduced route may
use `rewritten_covered` after its complete endpoint and length are checked.

In a canonical frame evaluate every hit and overlap on the same `normal s`.
`native_canonical_covered` uses the repository's certified symmetry table
and an explicit transporter from the legal normal state to the original.
The abstract `Frames` interface proves that two actions give the same image
precisely when their relative action belongs to the stabilizer. Its laws
must be supplied for the chosen action. `nativeStabilizer` tests equality
on the complete native state. Stabilizer sizes and orbit weights must be
computed separately from the first-arrival ownership partition.
`Accounting` proves weighted union, fresh-credit, overlap and complement
identities for finite representative lists. Supply actual orbit sizes as
weights for raw-state counts, or weight one for representative counts. The
caller must establish that the list has no duplicate canonical states and
that the Boolean tests and weights match their intended meanings.

`Example` checks two arrivals into one fixed labelled-edge block with four
distinct states, and a separate deliberate overlap. It does not certify an
entire checkerboard block. `upper_of_native_frames` exposes the outstanding
global representative-coverage obligation. No benchmark-to-global inference
is made here.

From `lean/` run `lake env lean -j1 ../upper/construct23/ArrivalUnion.lean`.

## Arrival-first B convention

For Global's right-action B masks use `Forward.emit`, which runs `arrival i`
first and `correction i k` second. `Forward.hit`, `union`, `missing`,
`overlap`, `owner` and the associated lemmas use this order. The cost is
the sum of the two actual word lengths. `Forward.native_covered` transports
the complete endpoint through the certified native symmetry table.

`Example.bControl` uses the real B faces 3, 4, 6, 7 (and inverses).
Two arrivals with nonempty B finishes give the same full state `[0,3,3]`.
`Example.b_order_matters` proves that `[3,3,0]` differs. This checks
overlap and the order mismatch on physical moves.

`conjugate_bridge` gives the physical alternative: a correction `k` after
arrival `u` can be moved before `u` as `u ++ k ++ back u`. The raw correction
cost is `2 * u.length + k.length` and the conjugate need not remain in B.
`native_frame_bridge` and `native_stabilizer_bridge` preserve the full
endpoint and its stabilizer under this equality. Use the forward interface
for the original B mask, or independently certify a reduced conjugate and
its membership before using the other convention.

`Forward.wordArrivals` allows every word on the supplied move set.
`Forward.dominated` proves that an arrival can be dropped when a permitted
route from another arrival reaches the identical aligned full state at no
greater total cost. `Example.b_dominated` checks this on actual B moves.
It gives a containment certificate for pruning, independent of a ball-mask
implementation. A match on edge coordinates alone is insufficient.
`Pruning.union_kept_iff` extends this to an entire finite arrival list. It
retains arrivals with no lower-ranked witnessed predecessor, where rank
orders by arrival cost and then index. The union is unchanged at every
budget. Finding the routes and checking their B membership remain separate
computational obligations.

## Multiple images in one destination

`Images.Offers N n` accepts a source predicate and a native symmetry index
per offer. The source predicate can include its own tail, arrival words and
cost mask. Each source must establish legality and a solution within the
same budget `n`. `extend_tail` charges the actual tail length when building
such a source. The destination key is supplied separately to `same_block`.

`hole_iff` identifies the exact complement as the intersection of all
transported source holes. `owner_exists` and `owner_unique` assign each
covered destination state to its first offer. `overlap_iff` requires equality
of complete transported states. `complementary_block` gives coverage of a
legal block when two offer families have no common hole. This permits
different tails and transports on the two sides.

`count_le_one` applies to disjoint offers on a duplicate-free index list.
`total_le` bounds the sum of offer multiplicities by the number of destination
entries times a verified pointwise overlap bound. Neither theorem assumes a
free symmetry action. To count distinct states, enumerate distinct destination
states or canonical representatives with the appropriate stabilizer weights.
The earlier `Frames.same_image_iff` supplies the relative-stabilizer test for
an action with proved composition and inverse laws. Native full-state equality
is the criterion for the concrete offers. Dividing by 576 is unjustified
without a free-action proof on the counted domain.

These are conditional coverage theorems. A physical application must still
prove its source predicates, cost masks, transport alignment, overlap bounds
or hole intersection, and any numerical orbit census.

## Extension by different tails

`TailImages.Offers N n` assigns each source its own frame, base budget and
tail. `budget` charges the actual tail length against the common final budget.
The destination is `run (Symmetry.act frame t) tail` in that order.
`hit_pullback` proves membership by undoing the particular tail on the
destination. `hole_iff` identifies the exact complement using all such
pullbacks. `overlap_pullback` tests two possibly different tails against the
same full destination. `complete_block` turns an empty intersection of
holes on a legal block into a solution bound for that block.

The kernel-checked `TailImages.Control.overlap` uses two distinct physical
seeds and tails that reach the same state. It illustrates why summing
extension sizes without overlap accounting can double count. This is a
small control, with no numerical claim about the 423-block panel.

For finite source lists, `TailImages.Offers.image_count` gives an exact
distinct-state count equal to the sum of source lengths. It requires
duplicate-free source lists, injective frame transport on each list, and
the cross-list pullback inequality for every pair of distinct offers.
`FiniteImages.exact_count` is the underlying disjoint-list lemma. Without
the cross-list inequality, use the ownership and overlap interfaces instead.
The count refers to the supplied physical lists and does not establish
their completeness or novelty against other inventories.

## Arbitrary overlap

`ExactUnion.collect` gives earlier lists ownership and filters later states
against the entire earlier list. `mem_collect` proves exact union membership.
`collect_nd` proves that duplicate-free input lists produce a duplicate-free
union. `length_cons` charges only the part of the remaining union absent from
the first list. These results accommodate triple and higher intersections.
They specify the result of a compressed implementation without asserting
that a large physical census has been kernel checked.
