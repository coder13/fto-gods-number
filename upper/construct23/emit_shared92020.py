"""Emit Lean mask/interval bookkeeping and optional physical range chunks.

The audit is pinned to replay-92020. Emission does not check all words in Lean.
Each RangeBatch must be checked individually before invoking rangeCriterion.
"""
from pathlib import Path
import argparse, json, gzip
import emit_closure_ranges as ranges
D = Path(__file__).with_name("shared92020-audit")

def load():
    data = json.loads((D/"audit.json").read_text())
    assert data["input_sha256"] == "24f9718c2e58044b4be5de03159e270590c42a8a5984e337c0fd58fa37b2fb55"
    bodies = [r["body"] for r in data["bodies"]]
    words = {}
    for line in gzip.decompress((D/"words.tsv.gz").read_bytes()).decode().splitlines():
        t,k,g,w,_ = line.split()
        words[int(t),int(k)] = int(g),[int(c,16) for c in w]
    return data,bodies,words

def plan(words):
    result=[]
    for t in range(8):
        ks=sorted(k for u,k in words if u==t)
        start=prev=None
        for k in ks:
            if start is None: start=k
            elif k != prev+1 or k-start == 256:
                result.append((t,start,prev-start+1))
                start=k
            prev=k
        if start is not None: result.append((t,start,prev-start+1))
    return result

def masks(data, chunks):
    lines=["import RangeMasks", "namespace Fto.Construct23.Shared92020Masks",
           "open Fto.Construct23.ResidualMasks Fto.Construct23.RangeMasks",
           "set_option maxHeartbeats 500000000", "set_option maxRecDepth 20000",
           "set_option exponentiation.threshold 20000"]
    for r in data["bodies"]:
        t, holes, mask = r["task"],r["missing"],r["mask_hex"]
        pairs=[(o,n) for u,o,n in chunks if u==t]
        lines += [f"def mask{t} : Nat := {mask}",
                  f"def holes{t} : List Nat := ["+",".join(map(str,holes))+"]",
                  f"def plan{t} : List (Nat × Nat) := ["+",".join(f"({o},{n})" for o,n in pairs)+"]",
                  f"theorem partition{t} (i : Fin 11520) : (mask{t}).testBit i.val = false ↔ i.val ∈ holes{t} :=",
                  f"  list_complement holes{t} i (by decide +kernel) (by decide +kernel)",
                  f"theorem planExact{t} : spans plan{t} = mask{t} := by decide +kernel",
                  f"theorem planned{t} (i : Nat) : (mask{t}).testBit i = true ↔",
                  f"    ∃ x ∈ plan{t}, x.1 ≤ i ∧ i < x.1+x.2 := by rw [← planExact{t}]; exact spans_spec _ _",
                  f"theorem count{t} : (holes{t}).length = {len(holes)} := by decide +kernel"]
    lines += ["#print axioms planned0", "end Fto.Construct23.Shared92020Masks"]
    (D/"Masks.lean").write_text("\n".join(lines)+"\n")

def glue(data):
    lines=["import FixedBodyCriterion", "import Shared92020Masks",
           "namespace Fto.Construct23.Shared92020Glue",
           "open Fto Fto.Construct23.FixedBodyCriterion Fto.Construct23.Shared92020Masks",
           "set_option maxHeartbeats 100000000"]
    for r in data["bodies"]:
        t=r["task"]
        n=int.from_bytes(bytes(24)+bytes.fromhex(r["body"]),"little")
        lines += [f"def body{t} : State := readSite {hex(n)}",
          f"theorem residual{t} (bs : List (RangeBatch body{t} 23))",
          f"    (shape : rangeShape bs = plan{t}) :",
          f"    (∀ i : Fin 11520, i.val ∈ holes{t} → legal (Fibre.join body{t} (Fibre.corner i)) →",
          f"       within (Fibre.join body{t} (Fibre.corner i)) 23) ↔",
          f"    ∀ s, legal s → Fibre.sameBase s body{t} → within s 23 := by",
          f"  apply plannedCriterion body{t} bs holes{t}",
          "  intro i",
          f"  have hit : (mask{t}).testBit i.val = true ↔ rangeHit bs i := by",
          f"    rw [rangeHit_shape, shape]",
          f"    exact planned{t} i.val",
          f"  rw [← partition{t} i]",
          f"  cases h : (mask{t}).testBit i.val <;> simp_all",
        ]
    lines += ["#print axioms residual0","end Fto.Construct23.Shared92020Glue"]
    (D/"Glue.lean").write_text("\n".join(lines)+"\n")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--masks",action="store_true")
    p.add_argument("--chunk",type=int)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    data,bodies,words=load()
    chunks=plan(words)
    assert sum(n for _,_,n in chunks)==len(words)==92020
    if a.masks:
        masks(data,chunks)
        glue(data)
        (D/"ranges.json").write_text(json.dumps(chunks,indent=2)+"\n")
    elif a.chunk is not None:
        assert a.out
        t,o,n=chunks[a.chunk]
        ranges.emit(t,o,n,bodies,words,a.out)
    else: print("chunks",len(chunks),"lanes",len(words))
if __name__=="__main__": main()
