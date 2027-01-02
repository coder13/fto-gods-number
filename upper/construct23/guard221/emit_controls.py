"""Emit two physical Lean controls from the frozen symmetry-selective routes.

Usage: python3 emit_controls.py MONTH_DIR SYMMETRY_TSV OUTPUT_LEAN
Generate SYMMETRY_TSV with export_symmetry.lean. Every emitted control
checks its own site and color transport against Lean's physical actions.
"""
import json
import sys
from pathlib import Path

base, sympath, output = Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])
model = json.loads((base/"guard219/model.json").read_text())
plan = json.loads((base/"guard221/orbit-cover.json").read_text())
routes = json.loads((base/"guard221/routes.json").read_text())
colors = json.loads((base/"guard221/color-routes.json").read_text())
moves = [bytes.fromhex(m) for m in model["moves"]]
group = [tuple(bytes.fromhex(x) for x in g) for g in model["group"]]
indices = {}
for line in sympath.read_text().splitlines():
    r,c,p,q = line.split("\t")
    indices[(bytes(map(int,p.split(","))),bytes(map(int,q.split(","))))] = (int(r),int(c))
assert len(indices) == len(group) == 576 and all(g in indices for g in group)
slots = [sorted(i for f in faces for i in range(36+3*f,39+3*f))
         for faces in ((3,4,6,7),(0,1,2,5))]
solved = bytes.fromhex(model["solved"])

def part_list(s, result):
    if not s:
        yield ()
        return
    import itertools
    a,*rest = s
    for b,c in itertools.combinations(rest,2):
        for p in part_list([x for x in rest if x != b and x != c],result):
            yield ((a,b,c),)+p

out = ["import Guard221Symmetry", "", "open Fto Fto.Construct23.Guard221Symmetry",
       "open Fto.Construct23.GuardSideCodec Fto.Construct23.GuardPatternTransfer", ""]
for side in range(2):
    parts = list(part_list(slots[side],None))
    found = None
    for index,(word,k,r) in enumerate(routes[side]):
        if len(word) != 2: continue
        part = parts[index]
        named = sorted({solved[i] for i in slots[side]})
        state = {i:named[j] for j,t in enumerate(part) for i in t}
        for m in word:
            state = {i:state[moves[m][i]] for i in slots[side]}
        target_side = plan["representatives"][r]["side"]
        p,c = group[k]
        after = {i:c[state[p[i]]] for i in slots[target_side]}
        match = next((v for v in colors[r] if v[0] == bytes(after[i] for i in slots[target_side]).hex()),None)
        assert match is not None
        _,k2,dsthex = match
        if k == 0 or k2 == 0: continue
        a,b = indices[group[k]],indices[group[k2]]
        q,d = group[k2]
        dst = bytes.fromhex(dsthex)
        f = []
        for i in slots[target_side]:
            j = p[q[i]]
            for m in reversed(word): j = moves[m][j]
            f.append(slots[side].index(j))
        src = [named[next(j for j,t in enumerate(part) if i in t)] for i in slots[side]]
        assert all(d[c[src[f[i]]]] == dst[i] for i in range(12))
        found = (index,word,k,k2,a,b,target_side,src,list(dst),f)
        break
    assert found is not None
    index,word,k,k2,a,b,t,src,dst,f = found
    def ls(xs): return "[" + ",".join(map(str,xs)) + "]"
    def fin(xs): return f"(fun i : Fin 12 => ({ls(xs)} : List Nat).getD i.val 0)"
    name = f"control{side}"
    out += [f"-- Native side {side}, partition {index}, actions {k}/{k2}.",
            f"def {name}Src : Slice := ⟨{str(bool(side)).lower()}, {fin(src)}⟩",
            f"def {name}Dst : Slice := ⟨{str(bool(t)).lower()}, {fin(dst)}⟩",
            f"def {name}F (i : Fin 12) : Fin 12 := Fin.ofNat 12 (({ls(f)} : List Nat).getD i.val 0)",
            f"theorem {name} (s : State) (h : sliceMatch {name}Src s) :",
            f"    sliceMatch {name}Dst (Symmetry.act ({b[0]},{b[1]}) (Symmetry.act ({a[0]},{a[1]}) (run s {ls(word)}))) := by",
            f"  apply route_sound {name}Src {name}Dst {ls(word)} ({a[0]},{a[1]}) ({b[0]},{b[1]}) {name}F",
            "  · decide +kernel", "  · decide +kernel", "  · exact h", ""]
output.write_text("\n".join(out) + "\n")
