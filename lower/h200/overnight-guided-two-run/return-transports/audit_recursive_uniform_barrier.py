"""Check whether the 21-turn sources admit another uniform fiber transfer."""
from pathlib import Path
import json
import struct
import subprocess
import tempfile
import time

root = Path(__file__).resolve().parent
started = time.monotonic()
rows = [tuple(map(int, l.split())) for l in
        (root / "uniform-fiber-weighted-routes.tsv").read_text().splitlines()]
budgets = {}
for _, key, _, _, budget in rows:
    budgets[key] = min(budgets.get(key, 23), budget)
keys = sorted(k for k, b in budgets.items() if b == 21)
assert len(keys) == 280
counts = dict(struct.iter_unpack("<QQ", (root / "center-word-all-source-counts.bin").read_bytes()))
population = 239500800 * 11520
with tempfile.TemporaryDirectory() as tmp:
    target, neighbors = Path(tmp) / "targets", Path(tmp) / "neighbors"
    with target.open("wb") as f:
        for key in keys:
            f.write(struct.pack("<II", key >> 19, key & ((1 << 19)-1)))
    subprocess.run([str(root / "fiber_neighbors"), str(root / "center-codes.bin"),
                    str(root / "fiber-actions.bin"), str(root / "fiber-moves.bin"),
                    str(target), str(neighbors)], check=True, stdout=subprocess.DEVNULL,
                   timeout=60)
    adjacent = [k for k, _ in struct.iter_unpack("<QH", neighbors.read_bytes())]
assert len(adjacent) == 16*len(keys)
assert all(k in counts and counts[k] < population for k in adjacent)
barrier = json.loads((root / "uniform-fiber-barrier.json").read_text())
assert barrier["global_upper_words_through19"] < population
out = dict(scope="No positive-length fixed tail can reduce these selected 21-turn "
                 "source fibers to a uniformly solved center-pair fiber. State-dependent "
                 "routes and finer partitions remain possible.",
           source_fibers=len(keys), one_move_routes=len(adjacent),
           distinct_neighbor_fibers=len(set(adjacent)),
           max_neighbor_words20=max(counts[k] for k in adjacent),
           fiber_population=population, global_upper_words19=barrier["global_upper_words_through19"],
           seconds=time.monotonic()-started)
(root / "recursive-uniform-barrier.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out), flush=True)
