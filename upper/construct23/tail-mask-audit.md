# Tail-mask coordinate audit

For a head endpoint (x), let (c) be its visible corner index and
(n=xK_c^{-1}). For an affordable B tail with permutation (K_kT_t),
the full endpoint is (nK_cK_kT_t=nK_{c k}T_t). Here multiplication
follows the native right-action order `step(K[c], K[k])`. The K and T
factors have disjoint supports. The implementation's corner permutation
lookup computes the same product on the 24 labelled corner sites. This
identifies the K factor because those sites distinguish all 11,520 K
elements. The terminal trit is unchanged by the K multiplication.

The audit reconstructs actual B words using the existing distance table,
then compares the full 60-site endpoint against the mask coordinate.
It tests noncommuting K factors and nonzero trits in both arms and several
frames, a two-head physical collision, and a 23-turn head with empty tail.
The independent geometric replay checks the concatenated word in reverse.
The two collision paths reach exactly the same full state.

Run `python3 -B upper/construct23/audit_tail_mask.py` from the repository
root. This reads the coordinator's frozen bank and `pair.in` at the
paths in the script. Input digests and all selected words are recorded
in `deep4-data/tail-mask-audit.json`. The check does not recompute the
full mask census or establish that all mask entries have been emitted.
