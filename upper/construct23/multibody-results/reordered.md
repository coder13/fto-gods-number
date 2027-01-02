# Reordered middle and correction banks

`EntranceObstruction.lean` proves coverage for reversed words and separation
under explicit body-preservation and injectivity hypotheses. A correction
that fixes the solved body need not fix a particular middle state's body.
The audit therefore tests preservation on each middle state.

Run `python3 upper/construct23/reordered_bank_audit.py --output /tmp/reordered.json`
from the repository root. The native audit checks 97 middles and 423 correction
words. It retains 20,775 valid pairs, producing 5,214 extra states per outer
edge over the forward wide bank. All 17 outer edges occur with identical
words in the depth-three bank, and the short correction states are a subset
of the wide bank. Thus the extra 88,638 fixed-frame states also lie outside
the union of the earlier wide and depth-three products. Costs are at most
4 + 18 + 1 = 23 turns.

The concrete filtering and counts are native checks. The Lean separation
lemma is conditional on its listed hypotheses. No overlap with other workers'
or later banks is claimed, and this does not establish global coverage.
