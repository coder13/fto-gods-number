# Priced sparse stripe residuals

This extends the sparse stripe gate with the cheapest witnessed
word length for each full state. It does not compute true distance.

A shell is indexed by stripe, witnessed price and opposite-palette
rank. Its bits are the corner ranks at that price. Shells are disjoint
within a stripe. The covered mask at budget b is the OR of shells
with price at most b. The residual is its complement after separately
removing the B03 exception mask. No dense stripe array is allocated.

For every bit, the provenance TSV records the input filename, zero-based
line number and paired symmetry index. Apply the symmetry to the
source state and conjugate its solution word. The code checks all
winning words in the native model and samples each price shell with
the geometric checker. Additional inputs are checked in both models.

The current five stripes have the following minimum **witnessed**
price histograms.

| Stripe | 19 | 20 | 21 |
|---|---:|---:|---:|
| B04 | 0 | 48 | 53 |
| B06 | 0 | 48 | 53 |
| B09 | 48 | 408 | 840 |
| B0a | 48 | 408 | 840 |
| B0d | 48 | 408 | 840 |

These are counts within the pinned union. The 19–21 prices are upper
bounds on distance. The same state may have an unrecorded shorter word.
B03 is excluded from these counts, including when an extra input
contains a 23-turn bypass.

Run from `lower/h200`

    python3 -B global_checker_stripe_price_masks.py /path/to/B-selected-positive.tsv

To incorporate another catalogue, supply a two-column file with full
state hex and solution word hex. One hex digit encodes one move.
Repeat `--extra` for multiple files and choose a separate output
directory to preserve the frozen results.

    python3 -B global_checker_stripe_price_masks.py /path/to/B-selected-positive.tsv --extra /path/to/receipts.tsv --output-dir /path/to/new-results

`read_shells` and `minimum_price` support target-owned membership
queries after checking the stripe's edge and selected palette.
Duplicate inputs were tested to leave the price histograms unchanged.
The five-stripe run took about 3.2 seconds, including input processing,
symmetry checks and replay. This is a catalogue union cost. It does
not include generating new routes or prove a global supply bound.
