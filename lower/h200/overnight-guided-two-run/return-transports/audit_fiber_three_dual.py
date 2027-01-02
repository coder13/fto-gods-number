"""Independently check the integer set-cover dual on all three-turn routes."""
from pathlib import Path
import json
import struct
import time

root = Path(__file__).resolve().parent
started = time.monotonic()
dual = json.loads((root / "fiber-three-move-dual.json").read_text())
scale, weights = dual["scale"], dual["weights"]
assert scale > 0 and len(weights) == 864 and all(w >= 0 for w in weights)
words = json.loads((root / "fiber-words-three.json").read_text())
raw = (root / "fiber-neighbors-three.bin").read_bytes()
assert len(raw) == len(weights) * len(words) * 10
# Distinct target incidences, grouped by source key.
incidences = sorted({(key << 10) | (i // len(words))
                     for i, (key, _) in enumerate(struct.iter_unpack("<QH", raw))})
last, total, maximum, sources = -1, 0, 0, 0
for item in incidences:
    key, target = item >> 10, item & 1023
    if key != last:
        if last >= 0:
            assert total <= scale
            maximum = max(maximum, total)
        last, total = key, 0
        sources += 1
    total += weights[target]
assert total <= scale
maximum = max(maximum, total)
out = dict(source_keys_checked=sources, distinct_incidences=len(incidences),
           maximum_source_weight=maximum, scale=scale, weight_sum=sum(weights),
           lower_bound=(sum(weights)+scale-1)//scale,
           seconds=time.monotonic()-started)
(root / "fiber-three-dual-audit.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out))
