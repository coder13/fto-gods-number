# Balanced centre indexing

The physical target schedule assigns each of the two centre palettes
a rank among strings of length 12 containing each of four colours
three times. The Lean specification now proves that its catalogue is
complete, duplicate-free, strictly lexicographically increasing and has
369,600 entries. Encode and decode are inverse. The cardinality proof
uses a small generated table of recurrence certificates, checked by
the kernel. It does not enumerate the full physical puzzle.

The native rank/unrank implementation is checked exhaustively against
balance, strict ordering and round-trip properties for all 369,600
indices. This is a computational check of Python, not a Lean proof of
the Python implementation or of physical reachability.

From the repository root, with the Lean project dependencies built

```sh
python3 -B lower/h200/generate_balanced_count.py
python3 -B lower/h200/check_balanced_index.py
cd lean
lake env lean Fto/Lower/BalancedEnumeration.lean
lake build Fto.Lower.BalancedIndex
```

The full schedule still requires the physical product decomposition,
edge representative completeness, coordinate linkage and certificates
for every owned target. These indexing results alone establish no
23-turn global bound.

`LegalCentrePalettes` additionally proves that both physical palettes
of every legal state are permutations of the solved palettes. It
links their native site order and colour labels to the balanced
catalogue, and proves that equal palette ranks identify the same
physical stickers. This is the necessary direction from legality to
the schedule. It does not prove that arbitrary choices of the two
palettes and other coordinates are jointly reachable.

`LegalCornerIndex` proves every legal state agrees on its 24 corner
stickers with a row of the existing closed Lean corner catalogue.
The native sorted corner order still needs a checked permutation to
that catalogue. This result does not assert uniqueness of the row.

`LegalEdges` proves the native 12-edge row of every legal state is
an even permutation of the solved row, with distinct values in
[24,36). Its proof checks an adjacent-transposition decomposition
of each physical move. `Signed` records the parity constructively.

`PhysicalCoordinates` proves that corner stickers, the native edge
row, and the two centre ranks together identify a legal state
uniquely. All 60 sites are covered. The converse assertion, that
every tuple of independently chosen coordinates is legal, is a
separate joint-reachability obligation.
