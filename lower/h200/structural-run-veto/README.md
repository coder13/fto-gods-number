# Run-count capacity checks

This extends the selected-slice singleton calculation from
`upper-here/selected.cpp` in the overnight review. The exporter pins the
selected-slice manifest and the exported model has SHA-256
`31c9df5884d71c1f0b60ca9f50c89b13772ed07f8e23a92fd9cc458f662b465e`.

At 21 turns the singleton-normalized tuple bound for eight runs is
73.7175–75.7214% of a selected slice. For nine runs it is already
175.1392–179.1095%, so the bound cannot exclude nine runs. Extending to
14 runs does not restore an exclusion. These are representation counts,
not distinct solved positions. The first eight rows reproduce the
overnight table exactly.

Two additional quotient attempts were inconclusive. `trace_pairs.cpp`
groups consecutive moves of each commuting opposite-face pair, retaining
the minimum possible checkerboard run count over the two orders of each
doubleton. Its nine-run bound is 224.5957–234.8332%. Its shallow full-state
domination and trace recurrence checks passed. `local_relations.cpp`
counts words avoiding locally dominated full-site relations through length
five and a commuting-singleton pattern. Its nine-run global bound is
214.6806%. It checks the chosen canonical representatives of all 37,665
full-site actions through depth four. Neither count improves the existing
singleton obstruction. They do not exclude unrestricted solutions.

Reproduce from the repository root with assertions enabled.

```sh
d=lower/h200/structural-run-veto
python3 -B "$d/export.py" "$PWD" > /tmp/fto-model.txt
for name in selected_extended trace_pairs local_relations; do
  clang++ -O3 -std=c++17 "$d/$name.cpp" -o "/tmp/fto-$name"
  "/tmp/fto-$name" < /tmp/fto-model.txt > "/tmp/$name.csv"
  cmp "/tmp/$name.csv" "$d/$name.csv"
done
python3 -B "$d/summarize.py" > /tmp/fto-summary.json
cmp /tmp/fto-summary.json "$d/summary.json"
```

The census uses the repository's move model, goal frames and legal-product
count as computational premises. A ratio above one is inconclusive.
