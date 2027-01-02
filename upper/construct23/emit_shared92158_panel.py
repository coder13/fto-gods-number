"""Generate one combined physical certificate for the four primary bodies.

Task 0 reuses the separately checked proof0 module. The other three packed
validity computations remain explicit kernel obligations.
"""
from pathlib import Path
import sys,json,hashlib,collections
from emit_shared92020 import load
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lower/h200"))
from model import solved,corner_tree,frames,play
D=Path(__file__).with_name("shared92158-panel")

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    _,bodies,words=load()
    for f in [D.parent/f"shared{n}-delta/new.tsv" for n in (92115,92139,92151)]+[D/"new.tsv"]:
        for line in f.read_text().splitlines():
            t,k,g,w,_=line.split()
            key=int(t),int(k)
            assert key not in words
            words[key]=int(g),[int(c,16) for c in w]
    corners=sorted(corner_tree())
    lines=["import Fto.Lower.GlobalRadius","import SharedProof0",
           "namespace Fto.Examples.Shared92158Primary",
           "open Lower","set_option maxRecDepth 30000",
           "set_option maxHeartbeats 500000000",
           "set_option exponentiation.threshold 200000",
           "def base0 : State := Fto.Examples.FamilyWaveBatch.base",
           "theorem complete0 {s : State} (hs : legal s) (hb : Fibre.sameBase s base0) : within s 23 :=",
           "  GlobalFamily.family base0 (by decide +kernel) Fto.Examples.FamilyWaveBatch.goals",
           "    Fto.Examples.FamilyWaveBatch.turns Fto.Examples.FamilyWaveBatch.valid (by decide) hs hb"]
    meta=[]
    for t in range(4):
        body=bytes.fromhex(bodies[t])
        rows=[words[t,k] for k in range(11520)]
        assert all(len(w)<=23 and play(corners[k]+body,w)==frames[g]
                   for k,(g,w) in enumerate(rows))
        canonical=("FTO1 "+body.hex()+"\n"+"".join("".join(format(m,"x") for m in w)+"\n" for g,w in rows)).encode()
        meta.append(dict(task=t,body=body.hex(),rows=len(rows),canonical_sha256=sha(canonical),
                         histogram=dict(collections.Counter(len(w) for g,w in rows))))
        if t==0:
            meta[-1]["status"]="Existing proof0; copied source was independently audited."
            continue
        base=int.from_bytes(solved[:24]+body,"little")
        goals=int.from_bytes(bytes(g for g,w in rows),"little")
        padded=[bytes(w).ljust(23,b"\xff") for g,w in rows]
        turns=[int.from_bytes(bytes(col),"little") for col in zip(*padded)]
        lines += [f"def base{t} : State := readSite {hex(base)}",
                  f"def goals{t} : Nat := {hex(goals)}",
                  f"def turns{t} : List Nat := ["+",".join(map(hex,turns))+"]",
                  f"theorem valid{t} : Sliced.good ⟨11520, GlobalFamily.rows base{t}, goals{t}, turns{t}⟩ = true := by decide +kernel",
                  f"theorem complete{t} {{s : State}} (hs : legal s) (hb : Fibre.sameBase s base{t}) : within s 23 :=",
                  f"  GlobalFamily.family base{t} (by decide +kernel) goals{t} turns{t} valid{t} (by decide) hs hb"]
        meta[-1]["status"]="Native replay passed; packed kernel computation pending."
    lines += ["theorem primary {b s : State} (hb : b ∈ [base0,base1,base2,base3])",
              "    (hs : legal s) (he : Fibre.sameBase s b) : within s 23 := by",
              "  simp only [List.mem_cons, List.not_mem_nil, or_false] at hb",
              "  rcases hb with h|h|h|h",
              "  · subst b; exact complete0 hs he",
              "  · subst b; exact complete1 hs he",
              "  · subst b; exact complete2 hs he",
              "  · subst b; exact complete3 hs he",
              "#print axioms primary","end Fto.Examples.Shared92158Primary"]
    text="\n".join(lines)+"\n"
    (D/"PrimaryPanel.lean").write_text(text)
    (D/"panel-manifest.json").write_text(json.dumps(dict(tasks=meta,lean_sha256=sha(text.encode()),
       scope="Four fixed physical bases. See kernel-audit.json for independent kernel check status."),indent=2)+"\n")
if __name__=="__main__": main()
