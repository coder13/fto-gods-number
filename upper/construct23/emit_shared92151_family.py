"""Pack the newly complete task 4 into one physical Lean family certificate.

The generated proof uses GlobalFamily.rows and checks every physical lane
in Lean. Full kernel evaluation is deliberately a separate explicit step.
"""
from pathlib import Path
import sys,hashlib,json,collections
from emit_shared92020 import load
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lower/h200"))
from model import solved,corner_tree,frames,play
D=Path(__file__).with_name("shared92151-delta")

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    data,bodies,words=load()
    for f in (D.parent/"shared92115-delta/new.tsv",D.parent/"shared92139-delta/new.tsv",D/"new.tsv"):
        for line in f.read_text().splitlines():
            t,k,g,w,_=line.split()
            key=int(t),int(k)
            assert key not in words
            words[key]=int(g),[int(c,16) for c in w]
    t=2
    body=bytes.fromhex(bodies[t])
    corners=sorted(corner_tree())
    rows=[words[t,k] for k in range(11520)]
    assert all(len(w)<=23 and play(corners[k]+body,w)==frames[g]
               for k,(g,w) in enumerate(rows))
    base=int.from_bytes(solved[:24]+body,"little")
    goals=int.from_bytes(bytes(g for g,w in rows),"little")
    padded=[bytes(w).ljust(23,b"\xff") for g,w in rows]
    turns=[int.from_bytes(bytes(col),"little") for col in zip(*padded)]
    ns="Fto.Examples.Shared92151Task2"
    text=f"""import Fto.Lower.GlobalRadius
namespace {ns}
open Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {hex(base)}
def goals : Nat := {hex(goals)}
def turns : List Nat := ["""+",".join(map(hex,turns))+f"""]
theorem valid : Sliced.good ⟨11520, GlobalFamily.rows base, goals, turns⟩ = true :=
  by decide +kernel
theorem family {{s t : State}} (hs : legal s) (orbit : Orbit.From (· = base) t)
    (hb : Fibre.sameBase s t) : within s 23 :=
  GlobalRadius.cover (n:=23) (r:=0) base (by decide +kernel) goals turns valid (by decide)
    hs ⟨[],t,by decide,orbit,hb⟩
theorem complete {{s : State}} (hs : legal s) (hb : Fibre.sameBase s base) : within s 23 :=
  GlobalFamily.family base (by decide +kernel) goals turns valid (by decide) hs hb
#print axioms complete
end {ns}
"""
    (D/"Task2.lean").write_text(text)
    canonical=("FTO1 "+body.hex()+"\n"+"".join("".join(format(m,"x") for m in w)+"\n" for g,w in rows)).encode()
    meta=dict(task=t,body=body.hex(),rows=len(rows),
              histogram=dict(collections.Counter(len(w) for g,w in rows)),
              canonical_sha256=sha(canonical),lean_sha256=sha(text.encode()),
              status="Native all-lane replay passed. Full Lean kernel evaluation pending.")
    (D/"task2-manifest.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(meta)
if __name__=="__main__": main()
