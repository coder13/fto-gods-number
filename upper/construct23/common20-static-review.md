# Static review of common20

Reviewed the scripts in the coordinator workspace without executing their
search or rebuilding masks. The unchanged and charged arms use the same
physical target cut from directed-validation ordinary.tsv row 20 and the
same 12 start frames. The charged arm starts with native move 0 and
includes it in the word. Both arms reconstruct the literal A/B word and
check its endpoint cut. For retained words, the geometric check replays
the inverse to the selected start frame.

The tail-mask formula agrees with the previously audited convention.
Writing the endpoint as `n K[c]` and the tail as `K[k] T[t]`, the
result is `n K[c k] T[t]`. The implementation computes the ordered
product on the distinguishing labelled corner sites. The trit stays
unchanged because the two factors have disjoint supports. Each head
contributes only the ball of radius `23 - len(word)`. The code keeps
the shortest literal head for each physical state within each arm.
Within a fixed normalized key it verifies the entire anchor, then uses
sets of coordinates to remove duplicates and subtracts the baseline
before counting fresh slots. This is valid under the existing physical
factor and distance-table identification.

The comparison covers only the generated bank for this target. It does
not establish exhaustive six-A coverage, full-block closure, or global
novelty. The 891279 field in run-frames is an old target-key probe and
has no special interpretation for this different target.

Reproducibility needs the hashes of the target row, `triple.in`, the
native move and frame tables, the distance table `pair.in`, and the
charged-join executable or source. Cached frame files are accepted by
existence alone. If inputs change, stale cache can invalidate completeness
and timing comparisons. A reconstructed replay still validates each
retained positive. Report search times separately from reconstruction,
masking and table generation. Cached elapsed times measure file reads.

For Lean, use a physically aligned head with a certified B word table and
the costed translated-ball criterion. The native bitmap union alone has
no proof of soundness. The separate action, word-cost, frame and anchor
linkage remain necessary.
