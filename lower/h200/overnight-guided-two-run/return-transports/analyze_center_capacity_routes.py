"""Enumerate the exact <=3-move projection neighborhood of the eligible fibers.

Run after run_center_word_capacity_routes.py completes. This counts possible
center targets only. It does not certify any eligible full-state fiber.
"""
from pathlib import Path
import json, struct, subprocess, tempfile

root = Path(__file__).resolve().parent
events = []
for line in (root/"center-word-routes-run.log").read_text().splitlines():
    try:
        events.append(json.loads(line))
    except json.JSONDecodeError:
        pass
eligible = [e for e in events if e.get("stage") == "eligible"]
capacity = next(e for e in events if e.get("stage") == "capacity")
assert len(eligible) == capacity["eligible_center_orbits"] == 10
assert sum(e["orbit_size"] for e in eligible) == capacity["eligible_raw_pairs"] == 3024
assert len({(e["a"],e["b"]) for e in eligible}) == len(eligible)
assert all(e["words"] >= 2759049216000 for e in eligible)
with tempfile.TemporaryDirectory(dir=root) as tmp:
    tmp = Path(tmp)
    targets, neighbors = tmp/"targets.bin", tmp/"neighbors.bin"
    targets.write_bytes(b"".join(struct.pack("<II",e["a"],e["b"]) for e in eligible))
    subprocess.run([str(root/"fiber_neighbors"),str(root/"center-codes.bin"),
                    str(root/"fiber-actions.bin"),str(root/"fiber-moves-three.bin"),
                    str(targets),str(neighbors)],check=True,stdout=subprocess.PIPE)
    data = neighbors.read_bytes()
    assert len(data) == len(eligible)*2913*10
    groups = []
    for i in range(len(eligible)):
        keys = {k for k,g in struct.iter_unpack("<QH",data[i*29130:(i+1)*29130])}
        groups.append(keys)
    def measure(keys):
        rows = tmp/"canonical.bin"
        rows.write_bytes(b"".join(struct.pack("<QH",k,0) for k in sorted(keys)))
        p = subprocess.run([str(root/"fiber_stabilizers"),str(root/"center-codes.bin"),
                            str(root/"fiber-actions.bin"),str(rows)],
                           check=True,capture_output=True,text=True)
        result = json.loads(p.stdout)
        assert result["source_keys"] == len(keys)
        raw = sum((576//int(s))*n for s,n in result["stabilizer_histogram"].items())
        return dict(orbits=len(keys),raw_pairs=raw,
                    stabilizers=result["stabilizer_histogram"])
    union = set().union(*groups)
    total = measure(union)
    per_source = [dict(source=e,neighborhood=measure(keys))
                  for e,keys in zip(eligible,groups)]
    assert total["raw_pairs"] <= 3024*2913
    assert len(union) <= sum(map(len,groups))
result = dict(scope="Exact center-pair targets reachable in at most three moves from any image of the ten necessary-capacity-eligible source orbits. No full-state solvability is claimed.",
              capacity=capacity,eligible=eligible,union=total,per_source=per_source,
              global_raw_center_pairs=369600**2,
              fraction_raw_pairs=total["raw_pairs"]/369600**2,
              theoretical_raw_upper_bound=3024*2913,
              distinct_target_orbit_upper_bound_from_union=len(union))
(root/"center-word-capacity-routes-verified.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({k:v for k,v in result.items() if k not in ("eligible","per_source")}))
