# Checkerboard edge relations

The edge projection gives a useful restriction on body-preserving loops. Each checkerboard run has an edge action in a subgroup of order 81. The two subgroups intersect only at the identity.

Consider a legal body with distinct edge labels. If two consecutive runs, one from each checkerboard, restore the body, their edge actions must multiply to identity. Trivial intersection forces both edge actions to be identity. With identity edge action, each run changes only its own one of the two disjoint center palettes and the corners. Since the combined word restores both palettes, each run already restores its own palette. Both runs therefore individually preserve the body.

Thus two-run body-restoring words add no corner actions beyond the library of individually body-preserving runs, even if one prices the two runs jointly. This statement assumes distinct edge labels and fixed physical coordinates. It does not exclude body-changing prefixes, three or more alternating runs, or a final rotated frame.

## Further edge-only check

Enumerating nonidentity trits finds no reduced alternating relation of length two or three. At length four there are 18 distinct products common to the two orders of the edge groups. Sixteen are direct commuting pairs. These are edge relations only. Their center and corner effects still need to be priced and checked before they can provide a physical certificate.

From the repository root run

```sh
python3 lower/h200/center-fibers-audit/checkerboard_edge_relations.py > /tmp/checkerboard-edge-relations.json
```

Compare with `checkerboard-edge-relations.json`. The script constructs the two projected groups from the native move permutations and records the length-four product matches.
