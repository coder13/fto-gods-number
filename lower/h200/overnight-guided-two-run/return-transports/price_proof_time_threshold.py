"""Compute throughput requirements without assuming a proof-generation rate."""
from pathlib import Path
import json

root = Path(__file__).resolve().parent
price = json.loads((root / "uniform-fiber-weighted-price.json").read_text())
inventory = json.loads((root / "uniform-source-inventory.json").read_text())
remaining = price["minimum_orbits"] - inventory["distinct_credited_orbits"]
assert remaining == inventory["remaining_obligations"]
rows = []
for days in (120, 150):
    seconds = days * 24 * 60 * 60
    rows.append(dict(days=days, required_new_orbits_per_second=remaining / seconds,
                     required_new_orbits_per_hour=remaining / (days * 24)))
out = dict(scope="Required rate if every remaining orbit is individually solved and "
                 "verified. This is not an observed rate or a completion estimate. "
                 "The route covers only the 864 selected center-pair targets.",
           remaining_orbits=remaining, target_rates=rows,
           measured_full_proof_rate=None, full_proof_time_estimate=None)
(root / "uniform-proof-time-threshold.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out))
