> Can we lean into any techniques using the fact that some pieces exist in their own orbit?

Yes. This is probably one of the best FTO-specific advantages.

An **orbit** means a set of pieces that can move among themselves but can never mix with other piece types. For regular FTO, the useful split is roughly:

```text
vertices:      960 states after whole-puzzle orientation normalization
edges:         239,500,800 states
center orbit A: 369,600 states
center orbit B: 369,600 states
```

The full state count factors as:

[
960 \times 239{,}500{,}800 \times 369{,}600^2
=============================================

31{,}408{,}133{,}379{,}194{,}880{,}000{,}000
]

This comes from FTO having 6 vertex pieces, 12 edge pieces, and two non-mixing sets of 12 center pieces, with even-flip, parity, identical-center, and whole-puzzle-orientation reductions. ([Jaap's Scratch Pad][1])

The key point: **you should exploit these orbits as separate coordinates, not as separate puzzles.** They are not fully independent because one face turn affects several orbits at once. But each orbit gives a smaller “shadow” of the full puzzle that is much easier to search exactly.

The most useful techniques are:

**1. Build one pattern database per orbit**

A one-center-orbit table is tiny:

```text
369,600 entries
```

That is basically free.

The edge table is larger but still practical:

```text
239,500,800 entries
~240 MB at 1 byte per state
~120 MB at 4 bits per state
```

Then your lower bound can be:

```text
h(state) = max(
    edge_pdb[state.edges],
    centerA_pdb[state.centerA],
    centerB_pdb[state.centerB],
    vertex_pdb[state.vertices]
)
```

Use `max`, not `sum`, unless you have a formal cost-splitting method. Since one move changes multiple orbits, summing can overestimate and break optimality.

**2. Use orbit projections as natural buckets**

Instead of saying “search all FTO states,” say “search all states with this edge arrangement” or “this center-orbit arrangement.”

Example bucket sizes:

```text
Fix edge state:
31.4e21 / 239,500,800 ≈ 1.31e14 states per edge bucket

Fix one center orbit:
31.4e21 / 369,600 ≈ 8.50e16 states per center-orbit bucket

Fix both center orbits:
31.4e21 / 136,604,160,000 ≈ 2.30e11 states per center-pair bucket
```

That does not solve the problem by itself, but it gives you much better ways to divide the proof.

**3. Build stabilizer move sets**

This is very important.

A **stabilizer** is the set of move sequences that leave one orbit unchanged while possibly changing other orbits.

For example:

```text
edge-neutral sequence:
    changes centers and/or vertices
    but returns the edge orbit to its original state

centerA-neutral sequence:
    changes edges, vertices, centerB
    but leaves centerA unchanged
```

These are useful because once you solve or fix one orbit, you can keep working without disturbing it.

A practical way to find them:

```text
1. Generate many short sequences.
2. Record their effect on one orbit, such as edges.
3. If two sequences have the same edge effect, then:
       sequence_1 followed by inverse(sequence_2)
   has zero net edge effect.
4. Keep that as an edge-neutral macro.
```

This is a good way to mine useful algorithms automatically.

**4. Use orbit-based phases**

A phase solver could look like:

```text
Phase 1: reduce edges to a target class
Phase 2: solve or restrict center orbit A
Phase 3: solve center orbit B while preserving previous work
Phase 4: finish vertices and cleanup
```

Or:

```text
Phase 1: solve both center orbits
Phase 2: solve edges using center-preserving macros
Phase 3: finish vertices
```

The exact phase order is a research question. The test is simple: after you “freeze” an orbit, does the remaining stabilizer still have enough freedom to solve the rest efficiently?

**5. Search for hard states by orbit vector, not one score**

Instead of scoring a candidate state with one number, track:

```text
edge distance
centerA distance
centerB distance
vertex distance
```

A promising hard state is not just one with hard edges. It is one where several orbits are hard at the same time, and solving one orbit tends to disturb another.

So candidate search should favor states like:

```text
edge_pdb high
centerA_pdb high
centerB_pdb high
no obvious short sequence improves all of them
```

That is where a 24-move lower-bound state is more likely to hide.

**6. Use orbit conflicts as a heuristic**

A very useful idea is to measure whether the “best” moves for one orbit are bad for another.

Example:

```text
moves that reduce edge distance tend to increase center distance
moves that reduce center distance tend to worsen edge distance
```

Those states are better hard-state candidates than states where all orbit distances are high but can be reduced together.

**7. Canonicalize each orbit separately**

For regular FTO, identical centers matter. In each center orbit, you should rank the visible color pattern, not labeled center pieces.

So do not store:

```text
center piece #1, #2, #3, ...
```

Store:

```text
which color is in each slot, with same-colored pieces treated as identical
```

This is why one center orbit is only 369,600 states instead of 12!.

**8. Use orbit-aware symmetry reduction**

When applying rotations, mirrors, and inverse-state equivalence, transform the orbit tuple:

```text
(vertices, edges, centerA, centerB)
```

Then choose the smallest canonical version.

One caution: depending on how you label the puzzle, mirror symmetry may swap the two center orbits. Your canonicalization should handle both:

```text
(centerA, centerB)
(centerB, centerA)
```

when that symmetry is valid.

**9. Use meet-in-the-middle on orbit coordinates**

For hard-state verification, you can search from the scramble side and solved side, but store only selected orbit coordinates.

For example:

```text
forward search:
    generate states from candidate up to depth d
    store edge + centerA projection

backward search:
    generate states from solved side up to depth N-d
    look for matching projections
```

This does not prove a full solution by projection alone, but it can massively reduce candidate checks and guide the deeper search.

The practical build order I would use:

```text
1. Implement separate ranks for vertices, edges, centerA, centerB.
2. Generate exact PDBs for centerA, centerB, and vertices.
3. Generate the edge PDB.
4. Add IDA* with h = max(all orbit PDBs).
5. Mine edge-neutral and center-neutral macros.
6. Use those macros to design phases.
7. Search for hard states with high orbit-distance vectors.
8. Turn the best phase split into bucket/coset proof machinery.
```

The big lesson is: **orbits do not reduce FTO to four independent puzzles, but they give you four smaller quotient puzzles.** Those quotient puzzles are exactly what you need for pruning, bucket design, phase solving, macro generation, and hard-state hunting.

[1]: https://www.jaapsch.net/puzzles/octaface.htm?utm_source=chatgpt.com "Face-turning Octahedron"


Yes. This is one of the most useful FTO-specific advantages.

Jaap’s description gives the key structure: FTO has **6 vertex pieces**, **12 edge pieces**, and **two separate sets of 12 center pieces that do not mix**. Vertices have only two orientations, edges have no orientation, edge permutation is even, vertex permutation is even, and same-colored centers are identical triplets in regular FTO. ([Jaap's Scratch Pad][1])

The center split is especially valuable.

A single center orbit has:

[
\frac{12!}{(3!)^4}=369,600
]

states.

Both center orbits together have:

[
369,600^2=136,604,160,000
]

states.

That means each individual center orbit is tiny enough to solve exactly. So yes, lean into the orbits hard.

The main techniques:

**1. Build separate coordinates for each orbit**

Do not represent the whole puzzle as one sticker array during search. Use separate packed coordinates:

```text
V  = vertex permutation + vertex flips
E  = edge permutation
C0 = first center orbit
C1 = second center orbit
```

Then a full state is roughly:

```text
(V, E, C0, C1)
```

This makes ranking, hashing, move tables, and pattern databases much cleaner.

**2. Build exact orbit pattern databases**

The obvious first databases are:

```text
vertex PDB: tiny
center-orbit C0 PDB: 369,600 states
center-orbit C1 PDB: 369,600 states
edge PDB: 239,500,800 states
```

The center-orbit PDBs are almost free. The edge PDB is larger but still very reasonable:

```text
edge distance table, 1 byte/state: ~240 MB
edge distance table, 4 bits/state: ~120 MB
```

Then your IDA* lower bound is:

```text
h(state) = max(
    vertex_pdb[V],
    edge_pdb[E],
    center0_pdb[C0],
    center1_pdb[C1]
)
```

Use `max`, not `sum`, because one face turn changes multiple orbits at once. Adding the distances would usually overestimate, which would break optimality.

**3. Consider a full two-center-orbit PDB**

This is much bigger, but not absurd:

```text
C0 × C1 = 136,604,160,000 states
```

Storage estimates:

```text
1 bit/state visited bitset: ~17.1 GB
4 bits/state distance table: ~68.3 GB
1 byte/state distance table: ~136.6 GB
```

That will not fit in a 4090’s 24GB VRAM, but it can fit on a large RAM machine or NVMe-backed system. It might be one of the most useful “serious” tables for FTO because centers are a huge part of the puzzle, and the two center orbits interact through shared moves even though the pieces themselves never mix.

**4. Use orbit fibers as buckets**

Instead of saying “search all FTO states,” say:

```text
fix E
search all states with this edge coordinate
```

or:

```text
fix C0
search all states with this center-orbit coordinate
```

or:

```text
fix E and C0
search the remaining fiber
```

A “fiber” is all full states that share the same projected orbit state.

For example, if you fix the edge coordinate, the remaining visible regular FTO state count per edge coordinate is about:

[
\frac{31,408,133,379,194,880,000,000}{239,500,800}
\approx 1.31 \times 10^{14}
]

That is still huge, but it is far smaller and much more structured than the full state space.

**5. Use a stabilizer-chain style proof**

This is a group-theory way of exploiting orbits.

Instead of trying to solve everything at once, define levels:

```text
Level 0: no orbit fixed
Level 1: edge orbit fixed
Level 2: edge orbit + one center orbit fixed
Level 3: edge orbit + both center orbits fixed
Level 4: solved
```

At each level, you precompute or search ways to move into the next smaller set.

This is similar in spirit to a phase solver:

```text
Phase 1: reduce edge coordinate
Phase 2: reduce center orbit C0
Phase 3: reduce center orbit C1
Phase 4: solve remaining vertices / cleanup
```

This may give good upper bounds even if it does not immediately prove the exact God’s number.

**6. Use orbit distance vectors to search for hard states**

For raising the lower bound, score states by their orbit distances:

```text
score(state) = (
    edge_pdb[E],
    center0_pdb[C0],
    center1_pdb[C1],
    vertex_pdb[V]
)
```

Then search for states where several orbit distances are high at once.

A good hard-state search should not only maximize one orbit. A state with very hard edges but easy centers may still be easier overall than a state where edges and both center orbits are all moderately bad and interfere with each other.

A useful scoring function:

```text
score =
    edge_distance
  + center0_distance
  + center1_distance
  + bonus if all three are high
```

Then mutate with random moves, conjugated cycles, and commutators, but verify final candidates with an exact optimal solver.

**7. Use orbit-aware symmetry canonicalization**

When canonicalizing states under rotation, mirror, and inverse, canonicalize each orbit coordinate too.

For regular FTO, this matters a lot because same-colored centers are identical. A bad implementation will accidentally treat labeled centers as distinct, turning the regular FTO into the much larger pure FTO.

Canonical form should respect:

```text
center orbit membership
identical center triplets
rotation symmetry
mirror symmetry
inverse equivalence
```

**8. Use different orbit projections for different jobs**

Different projections are useful for different parts of the project:

```text
edge-only:
    good for strong lower bounds

single center orbit:
    tiny, fast, useful everywhere

two center orbits:
    large but likely very powerful

edge + one center orbit:
    too large for a full table, but useful for bucket definitions

vertices:
    tiny, mostly useful as a tie-breaker or correctness check
```

The biggest warning is that **separate orbits do not mean independent solving**. A face turn changes edges, vertices, and centers together. So you can separate the representation and the lower-bound tables, but you cannot simply solve each orbit separately and add the move counts.

The best practical path is:

```text
1. Build V, E, C0, C1 coordinates.
2. Build exact PDBs for V, C0, C1.
3. Build exact edge PDB.
4. Use max(V, E, C0, C1) as the first IDA* heuristic.
5. Search for hard states using the orbit distance vector.
6. Experiment with a two-center-orbit PDB or bitset proof.
7. Build bucket/coset searches around fixed orbit coordinates.
```

So yes: for FTO, the separate center orbits are not just a detail. They are probably one of the main handles that could make a serious God’s-number search feasible.

[1]: https://www.jaapsch.net/puzzles/octaface.htm "Face-turning Octahedron"
