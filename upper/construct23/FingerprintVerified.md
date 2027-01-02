# Five-probe physical linkage

The five probes in `FingerprintFinite.key` are the same probes as in
`CornerFingerprint.key`. The kernel now proves that they distinguish all
11,520 labelled shell corner permutations. This removes the assumed
decoder round trip for `FingerprintPhysical.same_corner` and
`same_physical`. The latter also requires equality of the edge coordinate.

The ordering is only a hint. Each of 180 blocks checks the inverse rank
and strict adjacent ordering against the actual `Shell.perm` values.
The 12 group files keep kernel memory bounded. `FingerprintVerified`
combines the checks and proves injectivity by strict monotonicity.
`FingerprintInterleaved` uses this result to price both segments of
an A–middle–B or B–middle–A path using five probes, edge coordinates,
and shell reach bits. Both segment costs and the head and middle
are charged.

## Reproduction

With the repository's built Fto library on LEAN_PATH, run
`python3 upper/construct23/generate_fingerprint.py /path/to/lean`.
Build in dependency order with `lean -j1` and put the output directory
on LEAN_PATH.

1. FingerprintFinite, FingerprintData, FingerprintOrdering
2. FingerprintGroup0 through FingerprintGroup11, serially
3. FingerprintVerified, FingerprintPhysical
4. FingerprintInterleaved after GuardInterleaved and CheckerSideSwap

The compiled proofs use only propext, Classical.choice and Quot.sound.
A monolithic check exceeded the local memory limit and was stopped.
The chunked checks passed. This establishes the fingerprint and
conditional physical soundness, including repeated-color states.
It does not prove that every target has a matching priced route or
that the native slice counts are disjoint.

`FingerprintRoute.Route` packages the mixed-side certificate as a
parameterized family. `Route.solved` gives the charged bound for every
endpoint, and `after_access` transports it through a legal state and
charges the access word. `upper_of_routes` isolates the missing global
supply: every legal state must admit access of at most two turns and
a matching route of cost at most 21 in a paired symmetry frame.
The supply and coverage of any complete slice remain unproved.
Build FingerprintRoute after FingerprintInterleaved and SymmetryLegalTransfer.
