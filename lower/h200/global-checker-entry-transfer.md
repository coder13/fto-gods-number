# Priced entry transfer and exact short-entry blocks

Let H be either checkerboard action group, with native order 933,120 and
shortest-word price d_H. For a literal named palette z, let q=|zH|. Every
H orbit of full visible states meeting z contributes exactly |H|/q states
to that slice. The action is free on visible states: corners identify the
core, and distinct edge labels identify the trit. Thus this count includes
nonfree palette stabilizers without treating them as full-state symmetries.

The supply calculation counts normalized arbitrary entries from all 12
frames. Summing over entries whose palette lies in zH, times |H|/q, is an
upper bound because distinct entries can identify the same full orbit.
The priced calculation instead weights each entry by the number of H
actions carrying its palette to z at the remaining price. It still counts
with multiplicity. At total cost 23, entries of length at most 14 with
one priced checkerboard continuation cover at most 32.897148% of any named
slice. At total cost 21 the corresponding bound for entries through 15 is
37.142119%. These veto only this route grammar. They do not bound unrestricted
distance or account for other families.

The constructive short-entry test enumerates all locally normalized words
through depth 5 from every frame. Its full-state orbit key first normalizes
corners by the unique core and then minimizes the edge row over trits.
Consequently equal keys are equivalent under H, and unequal keys are
disjoint. Each stored key has an actual frame and word. For B continuations,
11,494 keys intersect the named slices and the exact union contains
180,921,600 states across the 24 disjoint literal slices. All roots were
dual-replayed, as were 64 sampled tails. The longest charged path is at
most 16. The per-depth cumulative counts and root ledger are in the
corresponding results files. No historical novelty is asserted.

Reproduce with Python 3 from lower/h200:
```sh
python3 -B global_checker_entry_supply.py
python3 -B global_checker_entry_priced.py
python3 -B global_checker_entry_blocks.py
python3 -B global_checker_entry_blocks.py --solve HEX60
```
The first two results use exact native price tables and native projection
counts. The last command reconstructs and dual-replays a word for a state
in the saved block ledger. The factorization and census are native
computational premises, not a new Lean proof of global coverage.
