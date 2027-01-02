# B03 native frame linkage

`B03Predecessors.lean` checks the physical named frame as action (3,13)
on B03, its literal 60-site encoding, and membership of named slice 12.
It also checks all six exceptional predecessors against the actual
B03Puncture states. Their outward heads are 27, 78, e5, 0b, ca, e.
These are move indices, not claims of shortest distance.

The physical path lifting lemma preserves word length under a generator.
The entrance predecessor lemma removes both free paired symmetries and
lifts the inverse physical word. Thus `upper_of_classification` needs
only a classification of the radius-two ball around y03, together with
global access and the 21-turn solve premise outside the deleted orbit.
For each word the classification must supply either a literal bypass
state or an actual safe entrance. There are 273 spellings (empty, 16
single, 256 double); the native audit reduces these to 225 distinct site
actions. Its 219/6 split has not been imported as a Lean proof.

Remaining linkage is the finite classification in the exact physical
model: for every distinct action, supply the safe move word, paired
indices, named slice and a proof that the full destination is outside
orbit03, or a literal bypass equality. Native fixed-side saturation
and Lean entrance selection must be related by the physical paired
action. The native 219 survivors are candidate receipts only until
these checks are linked. Global access and the priced 21-turn supply
remain separate premises. No new full-slice coverage is claimed.

From the repository root, with the existing compiled dependencies:

    LEAN_PATH="/private/tmp/fto-check23:$PWD/lean/.lake/build/lib/lean" lean -j1 -o /private/tmp/fto-check23/B03Predecessors.olean upper/construct23/B03Predecessors.lean
