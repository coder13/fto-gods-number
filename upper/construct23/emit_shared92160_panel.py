"""Assemble the eight fixed physical bodies, reusing the checked primary panel."""
from pathlib import Path
import sys,json,hashlib,collections
from emit_shared92020 import load
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lower/h200"))
from model import solved,corner_tree,frames,play
D=Path(__file__).with_name("shared92160-panel")

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    _,bodies,words=load()
    for f in [D.parent/f"shared{n}-delta/new.tsv" for n in (92115,92139,92151)]+[
              D.parent/"shared92158-panel/new.tsv",D/"new.tsv"]:
        for line in f.read_text().splitlines():
            t,k,g,w,_=line.split()
            key=int(t),int(k)
            assert key not in words
            words[key]=int(g),[int(c,16) for c in w]
    corners=sorted(corner_tree())
    assert len(words)==8*11520
    lines=["import PrimaryVerified","namespace Fto.Examples.Shared92160Panel",
           "open Lower Fto.Examples.Shared92158Primary",
           "set_option maxRecDepth 30000","set_option maxHeartbeats 500000000",
           "set_option exponentiation.threshold 200000"]
    meta=[]
    for t in range(8):
        body=bytes.fromhex(bodies[t])
        rows=[words[t,k] for k in range(11520)]
        assert all(len(w)<=23 and play(corners[k]+body,w)==frames[g]
                   for k,(g,w) in enumerate(rows))
        canonical=("FTO1 "+body.hex()+"\n"+"".join("".join(format(m,"x") for m in w)+"\n" for g,w in rows)).encode()
        meta.append(dict(task=t,body=body.hex(),rows=len(rows),canonical_sha256=sha(canonical),
                         histogram=dict(collections.Counter(len(w) for g,w in rows))))
        if t<4: continue
        base=int.from_bytes(solved[:24]+body,"little")
        goals=int.from_bytes(bytes(g for g,w in rows),"little")
        turns=[int.from_bytes(bytes(col),"little") for col in zip(*[bytes(w).ljust(23,b"\xff") for g,w in rows])]
        lines += [f"def base{t} : State := readSite {hex(base)}",
                  f"def goals{t} : Nat := {hex(goals)}",
                  f"def turns{t} : List Nat := ["+",".join(map(hex,turns))+"]",
                  f"theorem valid{t} : Sliced.good ⟨11520, GlobalFamily.rows base{t}, goals{t}, turns{t}⟩ = true := by decide +kernel",
                  f"theorem complete{t} {{s : State}} (hs : legal s) (hb : Fibre.sameBase s base{t}) : within s 23 :=",
                  f"  GlobalFamily.family base{t} (by decide +kernel) goals{t} turns{t} valid{t} (by decide) hs hb"]
    lines += ["theorem panel {b s : State}",
              "    (hb : b ∈ [Shared92158Primary.base0, Shared92158Primary.base1, Shared92158Primary.base2, Shared92158Primary.base3, base4, base5, base6, base7])",
              "    (hs : legal s) (he : Fibre.sameBase s b) : within s 23 := by",
              "  simp only [List.mem_cons, List.not_mem_nil, or_false] at hb",
              "  rcases hb with h|h|h|h|h|h|h|h"]
    for t in range(8):
        prefix="Shared92158Primary." if t<4 else ""
        lines += [f"  · subst b; exact {prefix}complete{t} hs he"]
    lines += ["#print axioms panel","end Fto.Examples.Shared92160Panel"]
    source="\n".join(lines)+"\n"
    (D/"EightPanel.lean").write_text(source)
    (D/"panel-manifest.json").write_text(json.dumps(dict(tasks=meta,lean_sha256=sha(source.encode()),
       scope="Eight fixed physical bases. See kernel-audit.json for kernel check status."),indent=2)+"\n")
if __name__=="__main__": main()
