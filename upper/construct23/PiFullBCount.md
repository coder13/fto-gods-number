# Pi audit of the costed frozen B route

Independent Pi audit of ad837699 and its shortlex tightening 04d11a4b.
The source definitions and scope are in
`lower/h200/center-fibers-audit/FULL_B_COSTED_ACCESS.md`.

Run from the repository root with
`python3 -B upper/construct23/pi_full_b_audit.py`.
The optional `--check-b` rebuilds the bounded native B BFS.
Check the standalone arithmetic and counting lemma with
`lean upper/construct23/PiFullBCount.lean`.

The counted objects are representations using a fixed four-turn head,
a B action, a fixed one-turn tail, an independently charged access word,
and one of 576 paired images. A shortest labelled B spelling costs d.
A shortest shortlex access spelling avoids every verified decreasing
labelled-site identity, so its length is at most 18-d. Counting all
such spellings gives an upper bound without requiring disjoint images.

The native B histogram, verified rewrite corpus, physical group and
legal-product census are computational premises. The Python audit
rechecks the corpus identities and symmetry action, and optionally B
distances. The Lean file checks numeric arithmetic and the conditional
finite counting implication. It does not formalize the native BFS,
physical encoding, or the coverage hypothesis. The ceiling excludes
only this charged route class, with its fixed base goal frame and paired
images. Other independently varying goal frames, multiple access segments,
and seam savings require separate accounting. No unrestricted distance
lower bound follows.
