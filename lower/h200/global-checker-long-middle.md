# Charged middle families and their limits

The construction starts at a solved frame followed by an anchor word, then
plays an A checkerboard action, a middle word, and a B checkerboard action.
The price is the sum of their lengths. No cross-boundary cancellations are
credited. The target is one of the 24 named side-0 slices in
`global-checker-guard-selected-slices.json`. A successful path supplies its
inverse as a solving word, followed by the inverse anchor word.

`global_checker_long_middle.py` retains one physical word for each chosen
edge double coset with trivial intersection of the two 81-element trit
groups. Distinct cosets have disjoint edge projections for a fixed anchor.
Inside a coset, the edge identifies both trits, the named side palette
identifies the A core, and corners identify the B core. The chosen anchors
have free side palettes and the corner projection is free. These facts give
injectivity for the counted routes. The code checks the projections and
uses the native exact checkerboard distances for both ends. The catalogue
does not include every physical action with a given edge double coset.

At budget 21 the four-turn catalogue gives 46,109,085,896 states across
the 24 slices, and the five-turn catalogue gives 102,676,897,769. Each
slice uses its own short anchor. One state in the latter union occurs in
the frozen witness bank. These numbers describe fixed-frame states and
do not establish novelty against other historical inventories.

## Weakest slice and complementary anchor

Slice 1 has 3,327,294,053 states with its original anchor. The candidate
selector ranks all 2,700 distinct anchors of length at most two from the
12 goal frames using a relaxed price bound. It selects frame 11 with
word `a6`, excluding the original. This is the maximum relaxed score,
not a claim of maximum actual marginal coverage. Its exact family has
3,447,072,121 states. The normalized full-state join finds zero shared
states between the two families and zero hits among the 559 frozen
bank states in this slice. Their union is 6,774,366,174 states. The join
normalizes by the unique B-core corner action and compares all 60 sites,
then checks both endpoint prices. Eight concrete witnesses were replayed
in both models. The join took about 24 seconds on the local CPU, including
catalogue and endpoint preparation. Candidate selection took about 10 seconds.

`global_checker_reverse_middle.py` separately prices B-middle-A on the
same candidate. It covers 3,024,978,759 states in about 28 seconds.
The target palette fixes the final A core, and the other palette fixes
the initial B core once the edge coset and trits are known. The overlap
with A-middle-B has not been measured. Do not add the two counts.

## Upper bound and break-even

`global_checker_long_middle_bound.py` counts all normalized middle words,
including nonfree cosets and all representatives. Same-face reduction and
ordering commuting neighbours preserve the action and never increase
length. For each right trit, the required target palette has at most the
anchor's A-core stabilizer many preimages. A maximum over A-core price
histograms bounds the number of affordable endpoint pairs. Summing over
all words and anchors can count the same state more than once, which
makes this an upper bound. It uses actual endpoint prices and includes
nonfree anchor stabilizers.

For all anchors through two turns, all middle words through five, and
A-middle-B in that order, the bound per named slice is
31,254,641,845,487,616 states at budget 21 and
99,721,216,471,882,752 at budget 23. These are 3.06495% and 9.77904%
of the 1,019,744,590,233,600,000-state slice. This veto applies to the
stated additive-price architecture. It excludes reversed order and
arbitrary interleavings. For one free anchor of cost two, the optimistic
word-count bound first permits 10% at middle depth 10 and a whole slice
at depth 11 at budget 21. Neither threshold guarantees actual coverage.

## Reproduce

Run from `lower/h200` with Python 3. The join reads the frozen candidate
JSON produced by the selector.

```sh
python3 -B global_checker_long_middle.py --depth 5
python3 -B global_checker_long_middle_bound.py
python3 -B global_checker_middle_complement.py
python3 -B global_checker_middle_join.py
python3 -B global_checker_reverse_middle.py
```

The corresponding outputs are under `results/global-checker-*`. The
counts and projection checks are native computational evidence. No new
Lean proof of the numerical census or global coverage is claimed.
