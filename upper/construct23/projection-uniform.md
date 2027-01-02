# Uniform center projections and prefix certificates

`Family215.b_mix_centers` constructs one B word of cost ≤11 that matches
any supplied B word on native center side 0 and any other on side 1.
`center_sides` and `center_sides_onto` check the physical site identification.
`b_read` checks conjugation at the site level. These results justify the
independence premise for the two center projections in the native
`fiber218` calculation.

`ProjectionUniform.agrees_run_iff` uses B-closure of the side and inverse
moves. `equal_fibres` reindexes a finite full-state list by a B word that
permutes that list and sends one representative to another. It proves equal
counts of full states over their side projections. `sides_closed` checks
the native sides. The permutation premise matters, including for any
restricted list of blocks.

The saved native histogram has 42 bins. Its multiplicities sum to
136,604,160,000 named center pairs and its weighted sum is
511,962,006,159,360 fixed-frame states. Its zero bin is 69,216,583,680.
This is a static check of the saved output, not a rerun. The code multiplies
the two component sizes and divides the number of states by that product.
For a full B orbit, the mixing theorem makes the joint projection the
product of the two side orbits. Reversibility makes the fibers uniform.
The reported total also needs exact full-orbit sizes, unique normalized
block keys, and disjoint frame images. The native frame maps must normalize
B and preserve each side's color domain. The saved frame group check and
the prior native intersection check supply computational evidence for
the frame argument. Their full Lean linkage and the native packed-key
normalizer remain open. The cardinality of an arbitrary legal center fiber
requires its own legal inventory argument before interpreting a full-fiber
claim. No complete center fiber was reported in this run.

`PrefixBank` transfers a valid physical target bank by a fixed prefix.
A source is `run target (back pre)` and its plan is `pre ++ tail`.
The replay and cost are checked. Inverting the prefix is injective on full
states, so a bank with distinct targets retains its size. A six-turn prefix
requires tails of at most 17 for a 23-turn certificate. The external
11,357/11,520 bank and its 4,424 eligible six-turn preimages are native
results; no bank payload or global novelty has been certified by this
module. The exact predicate is the full physical target match after the
prefix, with the charged tail length.

`CornerPrefixBank.aligned_parts` specializes the transfer to a
solved-base corner bank. The supplied word must replay on the actual
`join solved (corner i)`, the post-prefix base and corners must both
match, and prefix length plus tail budget must be at most 23.
`aligned_legal` shows what would close the whole aligned family: every
legal join must have a usable entry at that budget. The 163 missing entries
in the external bank prevent that unconditional conclusion even at budget
23. At budget 17 additional entries can be unusable by cost. The external
bank has not been imported into the Lean checker.

## Physical orbit inventory

`OrbitInventory215.inventory_mem` identifies the symbolic inventory with
exact B reachability for a legal physical state. Its length is 933,120.
`inventory_nodup` and `inventory_perm` require injectivity of
`Shell.perm` on its 11,520 indices. Under that premise,
`uniform_side` applies the reversible physical transport theorem directly
to this inventory, without evaluating the 933,120 states. This also
handles nonfree side stabilizers. The shell injectivity premise remains
to be discharged in Lean. The inventory is not a certificate that all
states are solvable within 23.

`CenterFiberGeneral.exact_fiber` supplies a physical bijection of
`Fin 239500800 × Fin 11520` with the legal states at any fixed named
center pair, using the legal palette realization theorem.
`pairRank_eq` and `pairRank_onto` identify and realize all 369,600²
named pairs. These inventory statements carry no move budget.
The remaining linkage includes shell-permutation injectivity, the
native packed normalization and frame/stabilizer accounting, and
verification that native weighted endpoint masks and costs describe
the intended physical inventory. The external corner bank remains a
separate charged predicate requiring a replay and prefix cost plus
tail cost at most 23.

## Discharged shell premise

`PhysicalOrbit215` imports the existing inverse codec
`Fto.NineIndex.hd`. Its `physical_inventory`, `physical_perm` and
`physical_uniform` require no shell-injectivity assumption. The
existing `decode_perm` theorem is the physical index left inverse.
The build used the checked `Fto/NineIndex/Range.lean` and
`Fto/NineIndex/Inverse.lean` sources, followed by the new linkage.
All three printed axioms are standard Lean axioms.

This closes distinctness, cardinality, reachability and transport for
the logical B inventory. It does not establish that a native packed
mask, frame quotient or histogram is equal to a count of this inventory.
That equality and the charged solution predicates remain separate
obligations. No global 23-turn result follows.

`PhysicalOrbit215.joint_uniform` extends the result to the union of both
center sides. Two independently supplied B words matching the respective
sides of a target give a single physical B word of cost ≤11 matching both.
Reindexing by that word equates the joint-fibre counts in the complete
physical B inventory. This does not require free side actions. The
native histogram still needs a checked correspondence between its
normalized keys, physical B orbits and multiplicities.
