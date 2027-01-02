# Counting distances

The early-stop searches establish supplied solution lengths. They do
not show that a position requires the length of its supplied word.
The `--distance-counts` option exhausts every required depth-22 shard.
At depth 23 it stops as soon as every row has a witness. The complete
depth-22 search rules out shorter words for any remaining rows.
The shortest retained word for each row gives its computed distance
through 23, assuming the search and symmetry reductions are complete
and correct. The `--all-shards` option remains available for a complete
search at both depths.

`distance_histogram.py` checks the plan and all required tight shards,
replays the retained words and their symmetry images, and counts the
minimum length for each of the 11,520 rows. Rows without a word are
reported as `beyond_or_unresolved`. A partial depth-23 search is accepted
only with a complete matching depth-22 search and witnesses for every
row. Its counts rely on the native search for the absence of shorter
words. They have not been proved by Lean.

The Runpod histogram runner enables this mode. The runner writes one record
per completed family to `distances.jsonl`. The shallow regression in
`distance_histogram_test.py` compares a complete depth-four run
against unrestricted enumeration of all words.

These are counts within one fixed edge and centre configuration,
using the twelve solved frames. Families can overlap under rotation
and symmetry. Their histograms cannot be summed to get the global
distance distribution without a separate disjoint coverage argument.

`family_progress.py` reports fully supplied families in the selected
1,438-family catalogue. That figure includes earlier positive witnesses
and is distinct from the number of exhaustive distance histograms.
