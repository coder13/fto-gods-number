# B03 single-orbit bypass certificate

Run `python3 -B verify.py` in this directory. No solver or network is used.

Let T be the union of the selected side-color slices in the pinned native
model, and O the 576 paired images of B03. If every state in T minus O
has a solution of length at most 21, every legal state has a solution
of length at most 23, subject to the native legal-palette premise.

The verifier checks the paired group, move and goal preservation, and
all 369,600 balanced palettes per side reaching the selection in at
most two moves. At one orbit representative it enumerates all 225
distinct full-site actions of length at most two. Exactly six starts
lose every same-side entrance after removing O. Equivariance transports
these to 1,728 distinct starts on each side. Every such start has a
recorded direct solution of length 22 or 23. The verifier checks all
3,456 words and the 23-turn B03 word. The rest retain a ≤2 entrance
into T minus O. Further deleted orbits require a joint loss check.

Model and fixtures were supplied by the independent overnight review
in `upper-here/model.txt` and `followup/B03*`. The original review
also dual-replayed the words in the geometric sticker model. This
standalone script checks the native tables and full-site words, not
the native-to-physical linkage or the exhaustive ≤21 exclusion.
The latter is separately audited in `../boundary-b`. This is a
conditional sufficient criterion, with no assertion of universal
≤21 supply in T minus O.

For repository linkage and independent geometric replay, run
`python3 -B verify.py --repo-physical`. This checks the copied move,
goal and paired-action tables against the repository's native model
and replays each word using `extend23.check` on the sticker model.
The default mode remains standalone.
