# Named-slice charged portfolio

`NamedSlicePortfolio.lean` links the physical center-fiber construction to
`FixedBodyPortfolio`. It proves a sufficient and necessary residual criterion
for a supplied aligned portfolio on one realizable named side. It also
composes such portfolios with the existing two-turn access theorem.

## Coordinates and scope

Choose a legal `t` matching the named slice `p`. For each opposite palette
`q : Fin 369600`, `fiber p t q` selects the corresponding legal center
pair. For each edge index `e : Fin 239500800`, `bodyAt` selects a legal
physical representative with those centers and that edge row. The selection
uses classical choice and unpriced repainting. It supplies no solving path.

* `bodyAt_covers` and `represents` establish physical base coverage.
* `base_coordinates` proves distinct palette/edge indices give distinct
  physical bases, without a free-action assumption.
* `canonical_join` proves every indexed corner join is legal and belongs
  to the named slice. The catalogue has
  369600 × 239500800 × 11520 = 1,019,744,590,233,600,000 indexed joins.
  This is an index count, not a new enumeration or a count of newly solved
  states. No symmetry multiplier is used.

## Charged coverage and exact gap

Supply a `Panel` and prove `aligned`: each panel base agrees physically
with the corresponding canonical base. Its `known` mask requires a
full-state soundness proof. Every exit requires a legal physical alignment,
including its stated paired symmetry and destination corner rank. An exit
of length `d` may only use a destination certificate priced at `k-d`, with
`d ≤ k`. `FixedBodyPortfolio.hit_sound` charges the actual move list.
Overlaps are allowed.

The exact unresolved predicate is `hole P k (q,e) i`: the existing mask
has no certificate at budget `k` and no affordable aligned exit reaches a
certified destination. `canonical_criterion` says that supplying a
`within ... k` certificate for every such hole is equivalent to solving
the whole named slice within `k`. A hole does not prove distance > k.
At k=21 the separate hypothesis of access to one supplied named slice in
≤2 moves, with the permitted paired symmetries, gives `upper 23` by
`upper_of_portfolios`.

## Remaining obligations

1. Supply actual panels with physically sound masks, charged exits and
   alignment for the chosen slice(s).
2. Certify every surviving hole at budget 21, or improve the panel until
   no holes remain. The theorem does not establish that any proposed
   native mask is complete or correct.
3. Prove two-turn access to the supplied slices for every legal state.
   Neither the finite coordinate count nor local controls prove access.

No new solved-state count or full-slice 21 bound follows from this theorem
alone. Native census totals and Lean-checked physical receipts remain
separate evidence.

## Kernel check

Build the Fto dependencies through `Fto.Lower.EdgePopulation` in `lean/`
with the project's Lean 4.37.1 toolchain. Compile the local imports in
dependency order into an isolated directory, including `CenterFixedFiber`,
`CenterFiberGeneral`, `CornerLoops`, `ParametricFamily`,
`CheckerSideSwap`, `Family215`, `Guard219Lift`, `Guard220Layers`,
`GuardPatternTransfer`, `GuardSideCodec`, `Guard221Universal`,
`SymmetryLegalTransfer`, `Guard221Symmetry`, `GuardSliceFiber`,
`PhysicalPortfolio`, `FixedBodyCriterion`, and `FixedBodyPortfolio`
(and their local imports). Set `LEAN_PATH` to that directory followed by
`lean/.lake/build/lib/lean`, then run
`lean -j1 -o /tmp/NamedSlicePortfolio.olean upper/construct23/NamedSlicePortfolio.lean`.
The printed theorem axioms are limited to propext, Classical.choice and
Quot.sound.
