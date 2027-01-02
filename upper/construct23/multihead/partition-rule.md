# One checked partition-cover rule

`PartitionRuleExample` instantiates the `mini4few.tsv` rule `bdf5 → ebdf5`.
It applies to any head of length at most 9 whose endpoint agrees at sites
38 and 36, and at sites 52 and 44. The alternate entrance uses `ebdf5`.
Its bridge `67efe` is an equality witness, not a free move sequence.
The shared 32 repairs are charged after the alternate entrance.
`PartitionBlock.covered` checks the cost and handles every B continuation.

`PartitionTransport.transport` lifts the marked-site equality to arbitrary
colors. The concrete bridge and all repair actions are checked by the Lean
kernel. `FiveProbeParity.same_shell_corner` proves equality of corner
actions from the five native probes for certified shell rows. Edge effects
must still be compared separately. These results do not certify that the
129 rules cover all 15,400 partitions. The remaining work is to check the
finite partition cover, the endpoint's membership in a legal partition,
and any distinctness or cost claims for the selected physical blocks.

The source rule is the `bdf5`, `ebdf5` record in the external `single4.json`.
`partition-rule.txt` records its 60-site bridge permutation. Reproduce the
32 proposed repairs with

```sh
tmp=$(mktemp -d)
mkdir "$tmp/run"
cp upper/construct23/multihead/model.txt "$tmp/model.txt"
cp upper/construct23/multihead/{shell.tsv,partition-rule.txt} "$tmp/run/"
mv "$tmp/run/partition-rule.txt" "$tmp/run/rule.txt"
c++ -O2 -std=c++17 upper/construct23/multihead/partition-rule.cpp -o "$tmp/check"
(cd "$tmp/run" && ../check)
cmp "$tmp/run/repairs.tsv" upper/construct23/multihead/partition-repairs.tsv
python3 upper/construct23/multihead/generate_partition_rule.py
```

Build `PartitionTransport`, `PartitionBlock`, and `PartitionRuleExample`
serially in the existing Lean environment. The concrete theorem passed
with `propext`, `Classical.choice`, and `Quot.sound`.
