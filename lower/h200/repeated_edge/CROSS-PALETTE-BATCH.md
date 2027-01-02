# Shared cross-palette filtering

The cross-palette projection belongs to Global Search. This experiment
factors its route palette images across all corners of a body after a
fixed prefix. The corner transition is independent of the body. The
same factorization is applied to the existing joint-palette gate.

On the frozen 32-body, 16-prefix panel, 5,898,240 prefix-position pairs
were tested per run. Every per-pair result agreed with the direct
calculation. The joint gate passed 3,712,209 pairs and the cross gate
reduced that to 3,380,838. Both passed all 368,640 distinct targets
across 16 prefixes. There were also no unique removals after eight
prefixes. A gate pass is only a necessary condition, never a solution.
The direct and fully factored gate medians were 2.021 s and 1.098 s.

A separate bounded continuation experiment used 131,072 tasks over 16
bodies, eight prefixes and 1,024 corners. Both versions exhausted every
task with no hits and no caps. The root prefilter reduced visited nodes
from 1,778,134 to 1,721,377. Search medians were 0.690 s and 0.634 s,
with about 9.95 s of common setup. Sixteen planted controls passed
independent native and physical replay. No new global coverage or GPU
speedup is credited. Prefixes are fixed, so exhaustion does not rule
out other prefixes or a full 23-turn solution.

Run with the joint bundle, cross bundle, ordinary descent mask and
weighted ratio table from the associated builders. Example

```sh
python3 -B lower/h200/repeated_edge/cross_palette_batch_gate.py /private/tmp/fto-joint-palette-bundle-v1 /private/tmp/fto-cross-palette-v2 /private/tmp/cross-gate-new.json --bodies 32 --prefixes 16 --offset 17 --seed 20270102
python3 -B lower/h200/repeated_edge/cross_palette_batch_search.py /private/tmp/fto-joint-palette-bundle-v1 /private/tmp/fto-cross-palette-v2 /private/tmp/fto-joint-descents-v2.bin /private/tmp/fto-joint-descents-v2.json /private/tmp/fto-ratio-built.bin /private/tmp/cross-search-new.json --bodies 16 --prefixes 8 --corners 1024 --cap 50000
```
