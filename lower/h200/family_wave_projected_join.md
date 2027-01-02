# Bounded body-projection join

The pilot reuses the lifted 11+12 single-target search. Instead of requiring
corner equality at the meeting point, it matches the edge and centre colours,
then inverts the left transform to recover the initial corner assignment.
It uses all 48 target variants and restricts the experiment to edge buckets
with trivial stabilizer. Each exported witness is reconstructed and checked
against the full 60-site and 72-sticker models. It is a positive search.

The frozen run sampled eight deterministically selected edge buckets and
one eighth of the centre keys. A hash on the centre key selects the same
keys on both sides. There were 57 matching row pairs, 46 distinct corners,
33 already in the 8,678-witness refresh, and 13 additional witnesses.
The run took 51.85 seconds including setup and replay. The native scan
took about 14.4 seconds for the eight buckets. Source acquisition was
excluded. The refresh is pinned by its uncompressed SHA256.

The complete generated-row counts in the native log are
2,779,120,608,816 left and 748,286,061,409 right. A linear extrapolation
of the sampled scan over 416,888 buckets gives approximately 208 single-core
hours per body. This is an order-of-magnitude CPU estimate. The sample
filters stored centre keys, not generated rows. Full table sizes, join costs,
different bodies, symmetry ties and GPU throughput remain unmeasured.
The sampled matches do not establish that every corner can be covered.
The method was stopped at this bounded pilot.

```sh
S=results/family-wave/body-pilot-audit-v1
R=results/global-checker-target-ownership-v1/body6576-refresh/union.tsv.gz
D=results/family-wave/body-projected-join-v1
python3 -B family_wave_projected_join.py "$S" NEW_OUTPUT \
  --buckets 8 --row-cap 16000000 --sample-bits 3 --exclude "$R"
python3 -B family_wave_projected_join_verify.py "$D" --exclude "$R"
```

An optional `--model` accepts the pinned single-target model file.
`--control --base 1 --left 0 --right 0 --buckets 1` exercises the
solved-state control. The native program is generated from the pinned
single-target source in a temporary directory. The report stores the input
model and source hashes. The verifier reconstructs the two full-site
midpoints and checks their equality before replaying each solution.

## Lifted-ball compression check

A separate 24.82-second CPU profile removed corners from the depth-eight
lifted ball key while retaining edge bucket, centre colours and labelled
centre sites. The 21,531,553 rows became 21,526,524 projected groups,
saving only 5,029 rows (0.0234%). Dropping labelled sites as well left
21,449,222 colour-only groups, but loses information needed to propagate
arbitrary target centre assignments. Even the valid projected grouping
must retain corner multiplicities to recover all target corners.

```sh
python3 -B family_wave_projection_profile.py MODEL NEW_OUTPUT
```
