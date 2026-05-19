# Architecture

This app is a command-line C++17/CUDA workbench with a reusable core library.

## State Model

Regular FTO state is represented as:

```cpp
struct FtoState {
    std::array<uint8_t, kNumVertices> vertex_perm;
    std::array<uint8_t, kNumVertices> vertex_ori;
    std::array<uint8_t, kNumEdges> edge_perm;
    std::array<uint8_t, kNumCenters> center_color;
};
```

The center model is regular FTO:

```text
same-colored centers are identical
```

The center pieces split into two 12-slot orbits. Each orbit has 369,600 states.
The full regular-center coordinate has 136,604,160,000 states, so current code
uses projections rather than a full center PDB.

## Moves

The move set is 16 face turns:

```text
R L U D F B BR BL
R' L' U' D' F' B' BR' BL'
```

Each is a 120-degree face turn. Move tables are generated from geometry and then
used as compact table lookups.

Required invariants:

```text
move^3 = identity
move followed by inverse = identity
scramble plus inverse scramble = solved
```

## Coordinates

The scalable path uses ranked integer coordinates:

```text
edge even permutation: 12! / 2 = 239,500,800 states
vertex canonical coordinate: 960 states
center orbit: 369,600 states per orbit
center pair projection: 48,400 states per tracked pair
center bridge projection: full center orbit plus one 3-center mask
```

Sticker/geometric models are useful for move generation and tests, but search
and proof work should move toward packed coordinates.

## Projections And Heuristics

Implemented heuristic projections include:

```text
edge projection
vertex projection
center orbit projection
center pair projection
center bridge projection stack
```

Projection distances are lower bounds and must be combined as:

```text
h(state) = max(h_edge, h_vertex, h_center, h_center_pair, h_bridge, ...)
```

Do not sum projection distances without a formal cost-partitioning proof.

## Pattern Databases

Current PDBs:

- Vertex PDB: in-memory.
- Center orbit PDBs: exact in-memory byte tables.
- Center pair PDBs: 16 exact in-memory byte tables.
- Edge PDB: disk table, CPU or CUDA generated.
- Center-bridge PDBs: disk tables under `data/bridges/`.

Edge table formats:

```text
byte: one byte per edge rank
nibble4: two 4-bit distances per byte, valid only through depth 15
```

Unset entries are represented as `0xFF` in byte tables.

## IDA* Verification

The verifier uses iterative deepening A*:

```text
for depth = 0, 1, 2, ...
    DFS with that depth limit
    prune when heuristic(state) > remaining_depth
```

If it finds a solution at depth `d`, that solution is optimal. If it exhausts
all depths through `d` with no solution, the state has lower bound at least
`d + 1`.

Current safe pruning includes avoiding immediate same-face repeats. Add stronger
canonical pruning only when the commutation rules are proven and tested.

## GPU Responsibilities

Good GPU work:

```text
bulk BFS for PDBs
frontier expansion
batch move application
parallel scoring of large candidate batches
atomic visited marking for BFS tables
bounded batched verifier suffixes
```

CPU-owned work:

```text
proof bookkeeping
recursive verifier control
table loading and validation
artifact metadata
case/report orchestration
```

Avoid naive full recursive IDA* and full-state graph storage on the GPU.
