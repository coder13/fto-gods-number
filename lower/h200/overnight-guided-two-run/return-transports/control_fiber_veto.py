"""Check whether the known 23-turn control rules out selected source fibers.

The projected distance from any symmetry image of the control is an upper
bound on the number of moves needed to reach a fiber. The triangle inequality
then gives a lower bound on the hardest full state in that fiber.
"""
from collections import Counter
from pathlib import Path
import json, os, struct, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, frames, play, undo, group_actions
from global_checker_guard_slice_seeds import S, transform
from extend23 import check, rename

started = time.monotonic()
control = bytes.fromhex((project/"results/single-target/A.tsv").read_text().split()[1])
a22 = json.loads((project/"results/single-target/A22.json").read_text())["result"]
a23 = json.loads((project/"results/single-target/A23.json").read_text())["result"]
assert a22["status"] == "conditional_exclusion" and a22["depth"] == 22
word = [int(c, 16) for c in a23["scramble"]]
assert len(word) == 23 and check(control, undo(word), 23) in frames
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
colors = ((39, 40, 42, 43), (36, 37, 38, 41))
digits = [{c: i for i, c in enumerate(cs)} for cs in colors]
def key(x):
    a, b = (rank[sum(digits[s][x[j]] << (2*i) for i, j in enumerate(S[s]))]
            for s in range(2))
    return a << 19 | b

control_key = key(control)
words = json.loads((root/"fiber-words-three.json").read_text())
assert len(words) == 2913
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp/"target").write_bytes(struct.pack("<II", control_key >> 19, control_key & ((1 << 19)-1)))
    subprocess.run([str(root/"fiber_neighbors"), str(root/"center-codes.bin"),
        str(root/"fiber-actions.bin"), str(root/"fiber-moves-three.bin"),
        str(tmp/"target"), str(tmp/"neighbors")], check=True, stdout=subprocess.DEVNULL, timeout=30)
    neighbors = list(struct.iter_unpack("<QH", (tmp/"neighbors").read_bytes()))
assert len(neighbors) == len(words)
near = {}
for wi, (k, gi) in enumerate(neighbors):
    if k not in near or len(words[wi]) < len(words[near[k][0]]):
        near[k] = wi, gi

reports = []
group = group_actions()
for name in ("two", "three"):
    rows = [tuple(map(int, line.split())) for line in
            (root/("fiber-"+name+"-move-cover.tsv")).read_text().splitlines()]
    ws = json.loads((root/("fiber-words-"+name+".json")).read_text())
    budgets = {}
    for _, k, wi, _ in rows:
        budgets[k] = min(budgets.get(k, 23), 23-len(ws[wi]))
    hits = []
    for k, budget in sorted(budgets.items()):
        if k not in near:
            continue
        wi, gi = near[k]
        path = words[wi]
        p, c = group[gi]
        state = transform(play(control, path), p, c)
        assert key(state) == k
        solution = rename(p, undo(path)) + rename(p, undo(word))
        assert check(state, solution, 23+len(path)) in frames
        lower = 23-len(path)
        hits.append(dict(key=k, budget=budget, control_distance=len(path),
                         conditional_lower_bound=lower, veto=lower > budget,
                         word=path, symmetry=gi, state=state.hex()))
    reports.append(dict(rule=name, source_fibers=len(budgets), hits=hits,
        vetoed=sum(r["veto"] for r in hits),
        control_distance_histogram=dict(Counter(len(words[near[k][0]])
            for k in budgets if k in near))))
out = dict(scope="Only the 23-turn control and center projections within three "
                 "moves are used. A veto depends on the native A22 exclusion. "
                 "No hit supplies an upper bound for a source fiber.",
           control_neighbor_orbits=len(near), reports=reports,
           seconds=time.monotonic()-started)
(root/"control-fiber-veto.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps({**out, "reports": [{k:v for k,v in r.items() if k!="hits"}
                                   for r in reports]}), flush=True)
