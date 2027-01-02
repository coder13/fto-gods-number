# Finding order-six witnesses by central inversion

The spatial inversion P exchanges each face with its commuting opposite
and reverses the turn sense. Its matching relabeling C fixes solved under
the action x ↦ C x P. Of the 11,876 order-six targets, 7,668 are also
fixed. For each move m the product m (P m P⁻¹) commutes with P. There
are eight such two-turn blocks, including inverses. Products of these
blocks from solved remain inversion-fixed.

The first search fixes one initial block and tries up to eleven blocks,
avoiding adjacent blocks on the same axis. The worker looks up the result
among the 96 distinct symmetry images of each target. After any hash
match it checks the entire state. Given a hit, the Python driver
inverts the word and transports it back to the requested representative.
Every accepted answer must pass `order_six.audit` on both models.

## Broadening the search

For a short word W = A B, commutation with P implies
A⁻¹ P A = B P B⁻¹. The probe joins sampled words of length up to
six per half on a hash of this equation restricted to corners and edges.
It checks whether C fixes the colors of the resulting state after the
site action P. Centers need not be distinct. Blocks satisfying the stronger
site-permutation identity W P = P W can be inserted between paired
words. Other blocks can only start at solved in this construction.

Removing endpoints already represented by paired blocks and keeping
one sampled block per endpoint orbit gave 788 blocks of 8–12 turns.
The one-block extension sandwiches each between paired words, subject to
the start condition above. The two-block extension uses the same first
block choices and 14,676 distinct symmetry images of the universally
commuting blocks in the second position. It allows paired runs before,
between and after these blocks. Every word must fit in 23 turns.

## Reproduction

Use Python 3 and a C++17 compiler. Run from the repository root.

```sh
python3 -B lower/h200/six_pair_search.py
python3 -B lower/h200/six_fixed_scan.py
# The independent six_alternate.tsv.gz must exist before the next step.
python3 -B lower/h200/six_two_scan.py
```

Each command reconstructs the queue using `order_six.targets()` and uses
the original 84 cases from `order_six.pilot()`. It verifies the answers
and checks an existing archive against the generated uncompressed rows.
If the archive is absent it creates it. Use `order_six.audit(queue, f)`
on each gzip text stream to verify existing evidence without regenerating
the searches. Deduplicate by target ID.

| Search | Candidate paths | Archive | Rows |
|---|---:|---|---:|
| Paired | 72,559,411 | six_pairs.tsv.gz | 77 beyond the pilot |
| One extra block | 197,437,524 | six_fixed.tsv.gz | 31 beyond the preceding two sets |
| Two extra blocks | 72,900,264 | six_two.tsv.gz | 12 beyond all preceding sets and six_alternate |

The independent 254-row threefold search overlaps the paired archive in
eight cases. The union with the 84 pilot cases has 450 distinct targets.
These are positive witnesses. Neither a missing case nor a supplied word
length establishes a minimum distance.
