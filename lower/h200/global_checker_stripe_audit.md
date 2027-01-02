# Shared-edge and stripe audit

The frozen review inventory lives in
`results/global-checker-stripe-audit-v1`. This is a conditional comparison
against the review's packed checkerboard slices, full-family list and
11,446 directly witnessed states. It is not a census of every historical
certificate. “Fresh” means absent from those specific inventories.

## Frozen 48-pair result

The independent audit replayed 502,263 bank entries, yielding 502,236
distinct states. The two banks contained 219,406 and 282,857 states,
with 27 in both. One state matched the frozen packed inventory and
502,235 were absent from the frozen inventories. This does not establish
novelty against other project records. No full global coverage follows.

All 48 edge classes were free and distinct. Reverse and repeated merges
agreed. A nonfree control collapsed 12 raw images to one canonical key
with edge stabilizer 48. All 32 planted packed controls passed. The audit
produced positive conservative cuts in all 67,705 visited sectors. The
cuts may overlap and cannot be added. The spectral cuts additionally
assume the stated incidence norm bound. The full audit took 41.48 seconds
on the local machine, excluding producer generation and subsequent
arithmetic verification. This is a CPU audit timing.

The follow-up computes the exact union of packed slices on these 48 edges.
The two sides contribute 11,566,080 and 6,670,080 positions, with six
intersections, for 18,236,154 packed positions. Adding producer witnesses
gives 18,738,389 positions. The frozen full82 and direct-review lists have
no entries on these edges, so this is the exact union for the frozen
inventory and producer. Other historical inventories remain unchecked. A physical 60-site
expansion independently checks a positive slice intersection. The updated
audit took 44.09 seconds, with the same exclusions as above.

`producer-sha256.json` identifies the 240 input files. Verify a frozen
producer directory before reproducing the audit with

```sh
python3 -B lower/h200/global_checker_stripe_manifest.py \
  lower/h200/results/family-wave/repeated-edge-v1 \
  --verify lower/h200/results/global-checker-stripe-audit-v1/producer-sha256.json
python3 -B lower/h200/global_checker_stripe_verify.py \
  lower/h200/results/global-checker-stripe-audit-v1/full
```

## Reproduction

From the repository root, with Python 3 and a C++17 compiler:

```sh
python3 -B lower/h200/global_checker_stripe_capacity.py
python3 -B lower/h200/global_checker_stripe_audit.py --output /private/tmp/stripe-regression
python3 -B lower/h200/global_checker_stripe_audit.py \
  --pairs lower/h200/results/family-wave/repeated-edge-v1 \
  --require-all --output /private/tmp/stripe-full
```

The last command requires the producer's 48 frozen pair directories.
The audit checks the frozen input hashes, all 48 selected edge
identities and free stabilizers, legal centre palettes, the supplied
60-site and geometric solution replays, and reconstruction of both
producer masks. It checks both merge orders and a repeated bank.
The native adapter verifies full-family symmetry closure and indexes
packed slices on the requested edges. Each packed slice is represented
by its normalized body and side. The adapter uses the inverse corner
action to test exact membership of a full target. It retains every
symmetry transporter when an edge is nonfree.

The report includes a 48-fold nonfree edge-stabilizer control, a
deliberately repeated witness, and 32 planted packed membership controls
across both sides. These are controls, with no extra global credit.

## Capacity certificates

For one fixed free edge, let G=11,520, U and W be the two palette
orbits, and m the number of selected side-0 stripes. The stripe
population is m G |W|. Each full side-1 owner contributes exactly
m G/|U| positions to that union of stripes. A side-0 stripe has a
capacity equal to G times its full slices plus its individual
witnesses. The audit takes the m smallest capacities. It charges all
full-family and direct-review entries on the edge to every cut, even
when they lie outside the sector. Thus the following is a conservative
lower bound on holes for the frozen catalogue:

    max(0, m G |W| - sum(smallest m capacities)
           - (# full side-1 owners) m G/|U| - edge allowance).

The reported cut endpoints suffice because the bound is linear between
equal-capacity endpoints. `failed-stripes.tsv.gz` records one positive
cut per rejected sector. Ties among equal capacities do not affect the
bound. Separate cuts can overlap and must not be summed.

The spectral test chooses low-capacity owner subsets on both sides.
Conditional on the fixed-sector normalized incidence having second
singular value at most 1/5, their joint population is at least

    G M [ab - sqrt(a(M-a)b(M-b))/5] / M²,

where M=|U||W| and a,b are the selected owner counts. Subtract both
capacity sums and the edge allowance. Integer square roots and ceiling
division give a conservative integer bound. The objective is separately
convex between capacity endpoints, so testing endpoints suffices.
`failed-spectral.tsv.gz` records positive cuts. The norm assumption is
not proved by this audit. The implementation is checked against exhaustive
small integer cut searches in 2,000 deterministic controls.

## Dense stripes

For sizes 640 and 11,520, the audit constructs actual packed and producer
bitmaps on one complete stripe, using blind and supplied selections.
The supplied selection maximizes an upper estimate from actual inventory
counts, with deterministic ties. The bitmap measures its exact union.
The 640 supplied stripe has 18 witnessed positions out of 7,372,800.
The 11,520 supplied stripe has 11,520 packed positions and 353 producer
positions, of which one overlaps, giving 11,872 out of 132,710,400.
Both blind selections are empty. Planted overlap controls are separate
from these observed counts.
The bit index is `w_index * 11520 + t`, with W rows sorted lexicographically
and t in the frozen core0 order. Each bitmap has 921,600 or 16,588,800 bytes
before compression. Side 1 is mapped into these coordinates using the
matching corner action and its inverse. The exact incidence is checked
against G/|U|, including a planted full-stripe overlap. Dense bitmap
hashes and counts are in `report.json`. Empty blind samples carry no
evidence of poor producer performance.

All results are conditional on the frozen state model, legal product
coordinates, and existing packed certificates. Individual positive
scrambles are replayed in both models. No missing bit proves distance
greater than 23. The audit supplies no global diameter proof or GPU
throughput estimate.
