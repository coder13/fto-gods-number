# Orbit-Based Strategy

This page turns the orbit ideas from `ideas.md` into practical project work.
It is a roadmap, not a claim that the full regular FTO God's number is known.

## Core Observation

Regular FTO naturally splits into smaller coordinates:

| Coordinate | States | Current role |
| --- | ---: | --- |
| Vertices | 960 after whole-puzzle orientation normalization | Tiny PDB and correctness check |
| Edges | 239,500,800 even permutations | Strong PDB and candidate driver |
| Center orbit C0 | 369,600 regular-center colorings | Tiny exact PDB |
| Center orbit C1 | 369,600 regular-center colorings | Tiny exact PDB |
| Both center orbits | 136,604,160,000 | Large future table or proof bucket |

The full regular FTO state count factors as:

```text
960 * 239,500,800 * 369,600^2
= 31,408,133,379,194,880,000,000
```

The practical lesson is:

```text
exploit the orbits as separate coordinates,
but do not treat them as independent puzzles.
```

One face turn changes several orbits at once. Projection distances are therefore
safe lower bounds only when combined with `max(...)`, unless a future formal
cost-partitioning proof says otherwise.

## Proof-Safety Rules

- Regular centers are identical by color.
- Orbit projections are lower-bound views, not cosets by themselves.
- Projection heuristics combine as `max(...)`, not `sum(...)`.
- Candidate scores may use non-admissible bonuses, but verifier pruning may not.
- Macro, phase, and symmetry pruning must be proven and tested before use in
  exact verification.
- For global counting arguments, overcounting reachable states is safe;
  undercounting is fatal.

## Immediate Uses

## Implemented So Far

The first orbit-based implementation is conflict-aware candidate selection.
This is search-side only; it does not change exact verifier correctness.

Implemented pieces:

```text
center0_h and center1_h candidate fields
--orbit-conflict-scoring in fto_find_candidates
orbit_conflict_score
orbit_best_child_h
orbit_escape_moves
orbit_stagnating_moves
orbit_conflict_moves
orbit_multi_improve_moves
orbit_legal_moves
```

Plain-English meaning:

```text
Before:
    prefer states with high projection distances.

Now:
    also prefer states whose legal next moves do not give an easy escape,
    and where improving one orbit tends to worsen another.
```

The campaign wrapper enables this path by default with
`-OrbitConflictScoring true`. Candidate reports, progress logs, chunk analysis,
case generation, probe logs, and the web monitor all understand the new fields.

Probe tooling can optionally use conflict gates:

```text
-MinOrbitConflictScore N
-MaxOrbitEscapeMoves N
```

Use those gates only after a few conflict-scored chunks establish normal ranges.
Until then, collect the telemetry without filtering too aggressively.

### 1. Keep Search Coordinate-First

The scalable state should continue to be expressed as:

```text
V  = vertex coordinate
E  = edge coordinate
C0 = center orbit 0 coordinate
C1 = center orbit 1 coordinate
```

Sticker/geometric state remains useful for tests and move generation, but the
long-run solver should prefer ranked coordinates and coordinate move tables.

Useful checks:

```text
edge rank/unrank round trips
vertex rank/unrank round trips
center orbit rank/unrank round trips
coordinate moves match geometric moves
regular center ranks treat same-colored centers as identical
```

### 2. Strengthen Orbit PDB Coverage

The current exact PDB stack already gets the cheap tables:

```text
vertex PDB
single-center-orbit PDBs
edge PDB
center-pair and center-bridge projections
```

The next serious orbit table to evaluate is the combined two-center-orbit table:

```text
C0 x C1 = 136,604,160,000 states
```

Storage estimates:

```text
visited bitset:      about 17.1 GB
4-bit distances:     about 68.3 GB
1-byte distances:   about 136.6 GB
```

This is not a comfortable local-VRAM table for a 24 GB GPU, but it may be
practical as a disk-backed, RAM-backed, or multi-machine table. It is likely
more useful than more tiny projections because it captures interaction between
the two center orbits under shared moves.

### 3. Score Candidates By Orbit Vector

Candidate search should keep and report the full orbit-distance vector:

```text
edge_h
center0_h
center1_h
center_pair_h
center_bridge_h
vertex_h
```

The verifier still uses:

```text
h = max(edge_h, center_h, center_pair_h, center_bridge_h, vertex_h, ...)
```

But candidate ranking can favor states where multiple orbits are hard at the
same time:

```text
rank_score =
    edge_h
  + center0_h
  + center1_h
  + center_pair_h
  + center_bridge_h
  + bonus_for_many_high_fields
  + bonus_for_orbit_conflict
```

This score is only for search ordering. It must not be used as an admissible
IDA* heuristic.

### 4. Measure Orbit Conflict

A promising hard state is not merely one with a high edge distance. It is one
where the obvious moves for one orbit are bad for another orbit.

A simple local conflict metric:

```text
for each legal next move:
    compute delta_edge
    compute delta_center0
    compute delta_center1
    compute delta_center_pair
    compute delta_bridge

reward states where:
    few moves reduce the current max heuristic
    edge-improving moves tend to worsen center fields
    center-improving moves tend to worsen edge or bridge fields
    no move improves several major fields at once
```

This is GPU-friendly when batched: generate many neighbor ranks, look up the
projection tables in bulk, then reduce per-parent conflict statistics.

### 5. Mine Orbit-Stabilizer Macros

Status: first edge-neutral macro miner implemented.

A stabilizer macro leaves one orbit unchanged while changing others.

Examples:

```text
edge-neutral macro:
    net edge coordinate is identity
    centers and/or vertices may change

center0-neutral macro:
    net center0 coordinate is identity
    edges, vertices, and center1 may change
```

Practical mining method:

```text
1. Generate many short move sequences.
2. Record their effect on one projection, such as edges.
3. When two sequences have the same projection effect, compose:
       sequence_a + inverse(sequence_b)
4. The result is neutral on that projection.
5. Score and deduplicate the macro by its effects on the other orbits.
```

Useful metadata for every mined macro:

```text
move sequence
length
neutralized projection
effect on V/E/C0/C1
inverse sequence
checksum or canonical key
```

These macros are useful for candidate generation, phase solving, and upper-bound
experiments. They should not become verifier pruning rules until their coverage
and optimality effects are proven.

The standalone macro miner is:

```text
fto_mine_stabilizers
```

Current scope:

```text
generate all reduced sequences up to length 5 or 6
record edge effect, center0 effect, center1 effect, and vertex effect
find pairs with matching edge effect
compose sequence_a + inverse(sequence_b)
emit edge-neutral macros
score emitted macros by center/vertex movement and length
write JSONL plus a short text summary
```

The tool is bounded by `--per-edge-limit` so depth 5/6 mining does not explode
into every possible pair from a large edge bucket.

Why this is next:

```text
conflict scoring tells us which states look stuck;
stabilizer macros give the search new ways to move through stuck regions.
```

Current outputs:

```text
macro length
neutralized orbit
move sequence
edge rank after macro, expected solved/identity for edge-neutral macros
center0 final rank from solved
center1 final rank from solved
center0_h
center1_h
center_pair_h
vertex_h
vertex rank effect
inverse sequence
source sequence pair
mining summary counters
```

Example smoke result at `--max-depth 3`: the tool found edge-neutral 6-move
macros that move one center orbit while leaving the other center orbit and all
edges solved. These are exactly the kind of controlled moves we wanted to start
feeding into candidate generation.

Once mined, these macros can be used in candidate search as occasional mutation
operators. That should create harder candidates than pure random append/mutate
steps because it can deliberately disturb centers while preserving edge work, or
vice versa.

Implemented follow-up:

```text
load mined macro JSONL files in fto_find_candidates
add --macro-mutation-rate for hill-climb and gpu-rank-beam
apply macros as occasional append/mutation operators
track macro_applied, macro_length, and macro_source fields in candidate reports
```

The lower-bound campaign wrapper can pass these through with `-MacroFile` and
`-MacroMutationRate`. Keep the rate modest at first, such as 3 to 10 percent,
because macros add CPU-scored candidates on top of the GPU beam.

Next practical learning step:

```text
compare chunks with and without macros
watch macro_mutation_candidates and macro_applied winners
keep macros only if they improve center/bridge/conflict fields or proof survival
```

### 6. Use Orbit Fibers As Future Buckets

A fiber is the set of full states sharing one projected coordinate.

Approximate sizes:

```text
fix E:
    31.4e21 / 239,500,800 ~= 1.31e14 states

fix one center orbit:
    31.4e21 / 369,600 ~= 8.50e16 states

fix both center orbits:
    31.4e21 / 136,604,160,000 ~= 2.30e11 states
```

These are still huge, but they are structured. A future bucket proof can use
fixed orbit coordinates, symmetry canonicalization, inverse equivalence, and
projection checksums to divide the full proof into reproducible work units.

### 7. Prototype Phase Solvers

Orbit phases may help decrease upper bounds even before a full proof exists.

Example stabilizer-chain shape:

```text
Level 0: no orbit fixed
Level 1: edge orbit fixed or restricted
Level 2: edge orbit plus C0 fixed or restricted
Level 3: edge orbit plus C0 plus C1 fixed or restricted
Level 4: solved
```

Alternative orders are worth testing:

```text
centers first, then edges
edges first, then centers
both centers as a joint target, then edges
edge plus one center orbit, then the remaining center orbit
```

The key experiment is whether the stabilizer of the already-fixed coordinates
still has enough freedom to solve the remaining coordinates efficiently.

### 8. Use Projection Meet-In-The-Middle Filters

For expensive verification and upper-bound experiments, use forward/backward
searches that store only selected projection tuples:

```text
forward from candidate:
    store E + C0, or E + center_pair, up to depth d

backward from solved:
    store matching projection tuples up to depth N - d
```

A projection match is not a full solution proof by itself. It is a filter that
can reduce exact checks and guide deeper search.

### 9. Canonicalize Orbit Tuples Under Symmetry

Symmetry reduction should operate on the tuple:

```text
(V, E, C0, C1)
```

The canonicalizer should account for:

```text
regular identical-center color triples
whole-puzzle rotations
valid mirrors, if included
inverse-state equivalence, if included
possible C0/C1 swap under valid symmetries
```

Every symmetry rule needs tests that compare canonical-coordinate transforms
against geometric state transforms.

## Lower-Bound Impact

Orbit work can raise the verified lower bound by improving candidate quality:

```text
stronger projection tables
better distance-vector scoring
conflict-aware local search
stabilizer macros that move through less-random hard regions
projection MITM filters for expensive candidates
```

This still proves lower bounds one candidate at a time unless paired with a
separate global counting proof.

## Upper-Bound Impact

Orbit work can decrease upper bounds by giving a structured phase solver or
bucket proof:

```text
solve/restrict one coordinate
use stabilizer macros to preserve it
solve/restrict the next coordinate
prove every bucket representative finishes within N
```

This is closer in spirit to a future full God's-number proof, but it needs
bucket definitions, symmetry reduction, durable artifacts, and independent
verification before it becomes a theorem.

## Suggested Build Order

Near-term:

1. Keep candidate reports rich in orbit-distance fields. Done for `center0_h`
   and `center1_h`.
2. Add conflict metrics to candidate scoring and progress logs. Done behind
   `--orbit-conflict-scoring`.
3. Add a standalone stabilizer-macro miner for edges and center orbits. Done
   for edge-neutral macros as `fto_mine_stabilizers`.
4. Feed mined macros back into candidate search as mutation operators. Done for
   hill-climb and GPU rank-beam with `--macro-file` and
   `--macro-mutation-rate`.
5. Run A/B chunks with macro rates around 3 to 10 percent and compare candidate
   quality.
6. Add tests for orbit tuple symmetry transforms.
7. Prototype projection MITM filters for deep candidate probes.

Mid-term:

1. Evaluate a disk-backed two-center-orbit table.
2. Try phase solvers in several orbit orders.
3. Turn useful phases into reproducible upper-bound experiments.
4. Design bucket proof artifacts around fixed orbit fibers.

Long-term:

1. Combine orbit buckets with symmetry and inverse equivalence.
2. Prove every reduced bucket solves within a target bound.
3. Preserve enough metadata for independent verification and handoff.
