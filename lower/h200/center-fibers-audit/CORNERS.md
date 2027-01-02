# Costed corner correction

A configuration can be certified by first aligning the edges and centers
to one fixed solved frame, then correcting the corners. The certificate
contains a move word for every legal corner configuration when the other
pieces are solved in that frame.

Let `x` be a legal position and `u` a word taking its edges and centers
to the chosen solved frame. Let `c` be the corner configuration after
applying `u`. The certificate gives a word `v_c` that solves the corners
and restores the solved edges and centers. Consequently

```text
D_fixed(x) <= length(u) + length(v_c)
```

The words use the project's face-turn metric. A position is certified
within 23 whenever the right side is at most 23. If `d_body(x)` is
the shortest word aligning the edges and centers to that frame, the
complete table also proves

```text
d_body(x) <= D_fixed(x) <= d_body(x) + 30
```

The left inequality follows by dropping the corner condition from a
solution. The right follows by appending the table correction. The
inequality applies to the specified fixed frame. The usual puzzle goal
also permits the other solved frames.

## Evidence and limits

The complete table contains 11,520 legal corner configurations.
Its words have lengths at most 23 for 11,357 configurations, 24 for
162, and 30 for one. These are constructive upper bounds. The table
does not prove that any of the remaining 163 configurations require
more than 23 moves.

For a given alignment cost (d), the number of corner configurations
certified by this table is as follows.

| (d) | Available correction budget | Certified corners |
| ---: | ---: | ---: |
| 0 | 23 | 11,357 |
| 3 | 20 | 9,308 |
| 6 | 17 | 4,424 |
| 9 | 14 | 1,886 |
| 10 | 13 | 815 |
| 11 | 12 | 461 |
| 12 | 11 | 113 |
| 13 | 10 | 17 |
| 14 | 9 | 17 |
| 15 | 8 | 1 |

For each fixed word (u), the inverse maps those corner configurations
to distinct legal starting positions. Different alignment words can
cover the same positions. Their counts cannot be added without
deduplication. No method for aligning arbitrary edges and centers
within a sufficiently small cost is established here.

## Reproduction

From `lower/h200`, check the delivered table and the transfer example.

```sh
python3 -B center-fibers-audit/verify_corner_certificate.py center-fibers-audit/corner-complete.json.gz
python3 -B center-fibers-audit/transfer_corner_certificate.py
```

The verifier checks all words against both the native and geometric
models and checks the corner projection against the independently
enumerated corner orbit. The transfer example checks 4,424 distinct
preimages for one six-turn prefix.

The construction uses a 6+6, 6+1+6 and 6+2+6 projected join to find
corner-only words. It composes words, cancels turns on the same face,
commutes opposite faces, and checks selected conjugations and
solved-state symmetries. Every accepted word is replayed. The final
completion uses shortest paths in a restricted macro graph and a
further pair search. To reconstruct the intermediate tables, use fresh
output paths or a fresh copy of this directory.

```sh
python3 -B center-fibers-audit/corner_join.py center-fibers-audit/corner-join-bank.json
python3 -B center-fibers-audit/corner_join13.py center-fibers-audit/corner-join13-bank.json
python3 -B center-fibers-audit/corner_join14.py center-fibers-audit/corner-join14-bank.json
python3 -B center-fibers-audit/corner_reduce.py --certificate /tmp/fto-corner-partial.json.gz
```

The completion script reads the named partial table in this directory.
Copy the newly generated partial table to that name in the fresh copy
before running the following command.

```sh
python3 -B center-fibers-audit/complete_corner_certificate.py /tmp/fto-corner-complete.json.gz
```

The intermediate join can choose different equal-cost witnesses across
C++ library implementations. Such choices may change the downstream
restricted search. Verify the generated certificate independently.
