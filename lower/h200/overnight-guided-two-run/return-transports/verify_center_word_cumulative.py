"""Verify the global cumulative count against independent normal-form totals."""
from pathlib import Path
import json, struct

root = Path(__file__).resolve().parent
events = []
for line in (root/"center-word-cumulative-run.log").read_text().splitlines():
    try:
        events.append(json.loads(line))
    except json.JSONDecodeError:
        pass
capacity = next(e for e in events if e.get("stage") == "capacity")
complete = next(e for e in events if e.get("stage") == "complete")
# Free product of four C3 x C3 factors has series
# (1 + 4t + 4t^2)/(1 - 12t - 12t^2).
f = [1, 16, 208]
for n in range(3, 21):
    f.append(12*f[n-1] + 12*f[n-2])
expected = 12*sum(f)
assert int(complete["weighted_cumulative_words"]) == expected
assert sum(capacity["orbit_size_histogram"].values()) == capacity["eligible_center_orbits"]
assert sum(int(k)*v for k,v in capacity["orbit_size_histogram"].items()) == capacity["eligible_raw_pairs"]
a = (root/"center-word-cumulative-counts.bin").read_bytes()
b = (root/"center-word-all-source-counts.bin").read_bytes()
assert a == b and len(a) % 16 == 0
result = {
    "scope": "Necessary word-capacity condition for a uniform full center-pair fiber at depth 20; words can collide in full states.",
    "total_center_orbits": 237227020,
    "total_raw_center_pairs": 369600**2,
    "fiber_population": 2759049216000,
    "eligible_center_orbits": capacity["eligible_center_orbits"],
    "eligible_raw_pairs": capacity["eligible_raw_pairs"],
    "max_cumulative_words": capacity["max_cumulative_words"],
    "eligible_orbit_size_histogram": capacity["orbit_size_histogram"],
    "weighted_cumulative_words": str(expected),
    "independent_total_matches": True,
    "all_source_query_counts_byte_identical": len(a)//16,
    "native_seconds": complete["seconds"],
    "limitations": "Eligibility does not show that a fiber is solvable; no full-state proof or runtime estimate follows."
}
(root/"center-word-cumulative-verified.json").write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps(result))
