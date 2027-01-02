# A-side paired certificates

`PairedConcrete.lean` proves the 23-turn bound for every A-only continuation of each of eight concrete framed entry states. The entry scrambles have length at most 13. A second aligned entry and the nonexceptional corner action establish the bound by `coverAlignedA`. The kernel checks the physical alignment on all 60 sites and the finite corner test for each entry.

These are eight concrete anchors, not a global proof. The symmetry images and their deduplication are accounted for separately in `family_wave_paired_symmetry.md`. The global union with other coverage remains unproved here.

Reproduce from the repository root with fresh output paths:

```sh
mkdir -p /tmp/fto-paired-repro
tar -xzf data/global-checker-packed-20261231.tar.gz -C /tmp/fto-paired-repro inputs/receipts.tsv
python3 -B lower/h200/global_checker_paired_lean.py /tmp/fto-paired-repro/inputs/receipts.tsv lower/h200/results/family-wave/paired-symmetry/paired-overlap-final.json /tmp/fto-paired-repro/PairedConcrete.lean
cmp lean/Fto/Lower/PairedConcrete.lean /tmp/fto-paired-repro/PairedConcrete.lean
cd lean
lake build Fto.Lower.GlobalCheckerSwap
LEAN_PATH=.lake/build/lib/lean lean Fto/Lower/PairedConcrete.lean
```

Input SHA-256:

- receipts.tsv: 64685cd343cb3ce233cafdfa4a3ae172b8878ff8c6e20dd6ddd89a68fa8b96ad
- paired-overlap-final.json: 31a2444defc6b19f072c3da551ae2dc83b76dd4282366800d04721a83a243c26

`CheckerSymmetry.lean` checks that each native symmetry generator maps an
entire checkerboard move class onto a class, and proves transport of
coverage through that generator. `PairedClosure.lean` applies this to
the eight concrete anchors and any finite sequence of generators.
The theorem is existential in the resulting side. Relating the native
enumeration of symmetry images to this inductive closure, and proving
the reported overlap counts in Lean, remain separate obligations.
