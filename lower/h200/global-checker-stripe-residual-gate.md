# Sparse exact residuals on pinned stripes

A stripe fixes the 12 labelled edge sites and the 12 sites of one
named center side. The other side has 369,600 balanced palettes, and
there are 11,520 visible corner states. The native legal-product
premise makes their Cartesian product the stripe population.

The gate ranks the opposite palette lexicographically among multiset
permutations of four colors, each repeated three times. It ranks the
corners using the deterministic `End(A).visible` table. Each palette
rank owns a 11,520-bit mask. Only nonempty masks are stored.

For each catalogue state, apply all 576 paired symmetries. Keep images
whose edge and selected palette equal the stripe key. A bit identifies
one full state in that stripe. OR is union and bitwise subtraction
gives the exact marginal. Missing palettes have zero covered bits.
For a present palette, the missing corners are the complement of the
covered mask in 11,520 bits. This represents the exact residual of
the supplied catalogues without visiting every position.

B03 is tracked separately as an excluded orbit. It receives no
21-turn credit. The base includes the pinned positives and four
fixed-schedule catalogues. The two- and three-run stages are disjoint
increments after removing the base and exception. The two new
physical stripe receipts are paired images of one new orbit. Their
words were transported and independently replayed in both models.

| Stripe | Base | Two-run new | Three-run new | Excluded | Missing in T minus O |
|---|---:|---:|---:|---:|---:|
| B04 | 100 | 0 | 1 | 1 | 4,257,791,898 |
| B06 | 100 | 0 | 1 | 1 | 4,257,791,898 |
| B09 | 1,296 | 0 | 0 | 0 | 4,257,790,704 |
| B0a | 1,296 | 0 | 0 | 0 | 4,257,790,704 |
| B0d | 1,296 | 0 | 0 | 0 | 4,257,790,704 |

The masks are exact for the named inputs and their paired images.
Other historical inventories are outside this accounting. These
stripes are not a partition of all named slices, and their counts
cannot be extrapolated to global coverage. The native product and
symmetry facts remain computational premises.

Run `python3 -B global_checker_stripe_residual_gate.py /path/to/B-selected-positive.tsv`
from `lower/h200`. The pinned source needs its sibling B03.tsv.
The JSON records input hashes, stripe keys, counts and replayable
incremental receipts. The compressed TSV stores label, stage,
palette rank and hexadecimal corner mask. The module provides
`read_masks`, `rank`, `unrank` and `classify` for target-owned queries.

The five-stripe run took approximately 1.6 seconds including setup
and replay. Work grows with catalogue size and symmetry images.
A large catalogue may need an edge index or streamed shards. This
does not price generation of new heads or establish a full-slice
algorithm.
