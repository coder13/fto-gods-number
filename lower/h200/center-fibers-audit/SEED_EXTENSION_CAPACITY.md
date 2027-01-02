# Capacity of charged extensions of the slice-six fiber

The fixed-trit construction in `upper/construct23/WeakSliceCore.md` has
4 entrance turns, a B word, and 1 exit turn. For each of the 11,520
corner cores, this calculation charges its shortest B word plus 5 turns.
It includes all 576 paired images of each source. The count is an upper
bound on states in the 24 named slices reachable by extending these
specific charged sources to a total of 21 turns.

Only the 12 center sites on the selected side are needed to test whether
an endpoint can lie in one of the 24 slices. Each move permutes those
sites. For a palette `p`, previous face `f`, and remaining budget `d`,
the dynamic program counts all words of length at most `d` that reach
any selected palette, forbidding consecutive turns of the same face.
The empty word contributes one exactly at a selected palette. Every
physical word can be reduced to this grammar without increasing its
length because each face has order three. The initial previous face is
unset. Summing the count over the source palette and budget histogram
therefore bounds distinct full endpoints from above. It counts collisions
and different words repeatedly.

The result is **7,448,684,716,953,684** target-hitting words, at most
**0.0304353%** of the 24-slice population of
24,473,870,165,606,400,000. Even if all were in one slice, the bound
would be **0.730447%** of that slice. This rules out these charged
sources and their continuations as a complete 21-turn certificate for
any named slice. It does not exclude cheaper ways to reach the sources,
other source families, or other solutions.

The calculation checks the physical source word for every core, replays
16 controls in both models, verifies native symmetry conjugation, and
checks the dynamic program against direct recursion through depth three.
The population uses the project's legal-product census. The source and
projection enumeration and this bound are native checks, not a Lean
theorem. No global novelty or diameter claim follows.

From `lower/h200`, with a C++17 compiler available, run

```sh
python3 -B center-fibers-audit/seed_extension_capacity.py
```

Compare with `center-fibers-audit/seed-extension-capacity.json` while
ignoring elapsed time.
