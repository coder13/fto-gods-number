# The second control for the fixed-side test

**Historical first control.** [The subsequent B03 decision](B03_PATCH.md) resolves the original fixed-side question under the native assumptions.

The 21-turn solution for boundary1 resolves a proposed falsification test positively. The universal fixed-side hypothesis is still open.

Using the two direct solutions for A followed by 03 and 09, I transported the words under all 48 paired symmetries fixing A. [All 96 distinct selected neighbors](A-selected-96.tsv) have 21-turn witnesses. The columns give the two moves from A, the full neighbor state and its solving word in native hex. The script checks the two-move neighborhood and verifies each solution from the neighbor and each 23-turn path from A with the native and geometric models. Exact distances depend on the release's native exclusion through 22.

The other distance-23 control B in the release also has 96 selected neighbors at two moves. Its stabilizer has size 16. In the complete symmetry action the 96 neighbors occupy six orbits, with 16 sampled neighbors per orbit. They are disjoint from the two A orbits. I checked the four published solution prefixes, the guard-slice witness bank, and both boundary1 subsequence banks. None gives a solution to those six classes via symmetry. These checks make no claim about other catalogues or unrestricted distance.

[The six control cases](B-aligned.json) could be checked together by a shared-body method. In the aligned frames there are just two distinct edge-and-center bodies. A+03 shares its body with B representatives 03, 04 and 06 after transport. A+09 shares its body with representatives 09, 0a and 0d. Each group also has its known A witness as a positive control. A search enumerating all paths solving a body can infer the starting corner row from each path and test membership in the three sought rows. An exclusion would require a complete search through 21 with all admissible frames, reductions and buckets checked. Partial searches for A cannot certify absence for B.

For clarity, B in this file uses the first row of the release's four.tsv. The B prefix labels refer to that orientation. The aligned JSON uses the indicated starting goal frame. For ordinary single_target input use the corresponding B*.tsv files instead. These are pure recolorings into the solved frame, each checked by single_target.read_case including the sticker scramble. The move words are unaffected by pure recoloring. No B search has been launched by this review.

Run `python3 -B followup/boundary_controls.py` from the review workspace with the local release and research checkout. The script accepts FTO_23 and FTO_H200 for custom locations. It uses the committed boundary1 decision, the frozen review palette model and the old control witness. See [check output](boundary-controls.log).
