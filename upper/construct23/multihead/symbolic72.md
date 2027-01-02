# Shared conditional certificate for 72 followed by B

`Symbolic72.covered` proves the rule for any solved frame, any head of at
most 11 moves, and any B-only continuation after 72. The head endpoint
must have equal values at sites 41, 43 and 51. The marked-site bridge
identity is checked on 60 sites and then transferred by substitution to
arbitrary colours. The bridge is an equality witness and its five moves
are never treated as free solution moves.

The ordinary case uses the radius-10 certificate, costing at most
11 + 2 + 10. For the 32 exceptional actions the shared table supplies a
correction of length at most 9 after 372, costing at most 11 + 3 + 9.
Lean checks the full corner action and edge effect of each table entry.
The table is independent of the head and its colours. The theorem does
not count distinct endpoints or establish coverage of all positions.

The source rule is the external `directed-validation/matched/symbolic`
handoff. Reproduce the table from the repository root with

```sh
tmp=$(mktemp -d)
mkdir "$tmp/run"
cp upper/construct23/multihead/model.txt "$tmp/model.txt"
cp upper/construct23/multihead/shell.tsv "$tmp/run/"
c++ -O2 -std=c++17 upper/construct23/multihead/symbolic72.cpp -o "$tmp/check"
(cd "$tmp/run" && ../check)
cmp "$tmp/run/symbolic72-repairs.tsv" upper/construct23/multihead/symbolic72-repairs.tsv
python3 upper/construct23/multihead/generate_symbolic72.py
```

Build `GuardedArrival`, `MultiheadAny` and `Symbolic72` serially using
the existing Lean environment. The kernel check of `covered` uses only
`propext`, `Classical.choice` and `Quot.sound`.

`SixProbe.same_physical_five_bit` separately proves that the five-probe
key plus one orientation bit suffices for B-word equality. It also checks
the edge action. The bit is `orientation (cWord w (probe 5))`; the sixth
probe is tip 2. Five probes alone still rely on the unproved decoder
round trip in `CornerFingerprint`.
