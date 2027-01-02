"""Cross-check sampled projected routes directly against the sticker model."""
from pathlib import Path
import json, os, struct, subprocess, sys, tempfile

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, group_actions, step
from global_checker_guard_slice_seeds import S

events = []
for line in (root/"center-word-routes-run.log").read_text().splitlines():
    try:
        events.append(json.loads(line))
    except json.JSONDecodeError:
        pass
eligible = [e for e in events if e.get("stage") == "eligible"]
assert len(eligible) == 10
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {v:i for i,v in enumerate(codes)}
colors = ((39,40,42,43),(36,37,38,41))
digits = [{c:i for i,c in enumerate(side)} for side in colors]
words = json.loads((root/"fiber-words-three.json").read_text())
group = group_actions()

def make_state(a,b):
    x = bytearray(range(60))
    for side, index in enumerate((a,b)):
        for i,j in enumerate(S[side]):
            x[j] = colors[side][(codes[index] >> (2*i)) & 3]
    return bytes(x)

def project_pair(x, p, c):
    indices = []
    for side in range(2):
        code = sum(digits[side][c[x[p[j]]]] << (2*i)
                   for i,j in enumerate(S[side]))
        indices.append(rank[code])
    return (indices[0] << 19) | indices[1]

with tempfile.TemporaryDirectory(dir=root) as tmp:
    tmp = Path(tmp)
    target, output = tmp/"targets.bin", tmp/"neighbors.bin"
    target.write_bytes(b"".join(struct.pack("<II",e["a"],e["b"]) for e in eligible))
    subprocess.run([str(root/"fiber_neighbors"),str(root/"center-codes.bin"),
                    str(root/"fiber-actions.bin"),str(root/"fiber-moves-three.bin"),
                    str(target),str(output)], check=True, stdout=subprocess.PIPE)
    rows = list(struct.iter_unpack("<QH",output.read_bytes()))

full = "--all" in sys.argv
sample_indices = range(len(words)) if full else [0,1,16,207,208,1023,2048,2912]
checks = 0
for i,e in enumerate(eligible):
    source = make_state(e["a"],e["b"])
    orbit = {project_pair(source,p,c) for p,c in group}
    assert len(orbit) == e["orbit_size"]
    for k in sample_indices:
        state = source
        for move in words[k]:
            state = step(state,moves[move])
        canonical = min(project_pair(state,p,c) for p,c in group)
        assert canonical == rows[i*len(words)+k][0], (i,k)
        checks += 1
result = dict(source_orbits=len(eligible),routes_checked=checks,
              source_orbit_sizes_checked=True,physical_model_matches=True)
(root/("center-word-routes-full-physical-audit.json" if full else "center-word-routes-physical-audit.json")).write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
