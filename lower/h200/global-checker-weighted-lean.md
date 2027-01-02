# Weighted checkerboard certificates

`GlobalCheckerWeighted.weighted` proves a 23-turn solution for every A-only
continuation when the base has a 13-turn solution, an aligned second entry
has a 14-turn solution, and its nine-turn balls cover the 32 possible
ten-turn tails. For all other actions the checked ten-turn theorem supplies
the first route. The test is `clears d`, evaluated by the Lean kernel.

`WeightedConcrete.lean` checks the actual entry alignment and the
nine-turn test for each of the 118 selected native representatives.
`WeightedClosure.lean` extends their coverage to arbitrary sequences of
the verified puzzle symmetry generators. The closure theorem uses either
checkerboard side as appropriate. Its axioms are propext, Classical.choice,
and Quot.sound.

The native overlap audit reports 5,285,166,912 additional positions modulo
free rotations relative to the earlier packed and paired inventory, after
side exchange. This is conditional on the native block partition and
symmetry accounting. The Lean files certify the representative blocks and
symmetry transport, while the numerical overlap accounting and global
coverage remain separate obligations.

Reproduce the generated files from the repository root using fresh paths.

```sh
mkdir -p /tmp/fto-weighted-repro
tar -xzf data/global-checker-packed-20261231.tar.gz -C /tmp/fto-weighted-repro inputs/receipts.tsv
python3 -B lower/h200/global_checker_weighted_lean.py \
  /tmp/fto-weighted-repro/inputs/receipts.tsv \
  lower/h200/results/family-wave/paired-symmetry/weighted-prefix-audit.json \
  /tmp/fto-weighted-repro/WeightedConcrete.lean \
  --closure /tmp/fto-weighted-repro/WeightedClosure.lean
cmp lean/Fto/Lower/WeightedConcrete.lean /tmp/fto-weighted-repro/WeightedConcrete.lean
cmp lean/Fto/Lower/WeightedClosure.lean /tmp/fto-weighted-repro/WeightedClosure.lean
cd lean
lake build Fto.Lower.WeightedClosure
```

The native audit JSON has SHA-256
`cc75f5f7cb5967617ada12de5820da63c1c8e515e6b3d8671c69788f6cee0576`.
