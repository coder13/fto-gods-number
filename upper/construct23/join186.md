# Rebuilt draw-55 receipts and aligned costed unions

The frozen source is `deep4-data/wave186-join-receipts.json`. Its SHA-256 is
`b6d98d86c9c5f7446f1b1f14fa5af4960eb3b4aef4bd5522abec196be4667fb6`.
Both supplied 23-turn words start at solved frame 0 and reach the supplied
60-site states. Combining adjacent turns of the same face modulo three
produces 18-turn words. Both originals and reductions pass native and
independent geometric replay in both directions.

The two normalized corner keys are 9271596 and 3478251. The physical
edge/inactive-centre cut belongs to draw 55's 81-element trit orbit in
both cases. The corner factor is checked to fix this cut. After aligning
both factors, neither key equals the certified draw-55 key 891279.
The named wave185 complete-block archive and wave186 baseline headers
contain no matching key in the same literal cut orbit. This comparison
does not cover all historical partial receipts or symmetry images.
A witness certifies one state. Neither new key establishes full-block
coverage.

Run `python3 -B upper/construct23/audit_join186.py` from the repository
root. The archive comparison additionally reads the coordinator's frozen
work directory named in the script. The saved output is
`deep4-data/join186-audit.json`.

`Join186Panel.lean` checks the two reduced inverse solutions using packed
physical replay. `AlignedCostedUnion.lean` proves a general criterion for
the union of charged heads and tails after a full-state symmetry
transporter. It requires equality with the physical destination after
transport. The first-owner lemmas handle overlapping receipts without
assuming free action. The exact remaining obligations are the
intersection of the old-mask complement and the new receipt complement.
The transporter collision theorem in `ArrivalUnion` identifies equal
images via the stabilizer. Numerical orbit counts still require a
separate stabilizer census.
