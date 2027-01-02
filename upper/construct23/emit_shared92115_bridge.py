"""Link checked 92115 delta receipts to fixed-body corner obligations.

Compile the generated bridge parts after the corresponding receipt parts.
The final criterion remains conditional on checked 92020 range batches.
"""
from pathlib import Path
from collections import defaultdict
import json
D=Path(__file__).with_name("shared92115-delta")

def main():
    old=json.loads((D.parent/"shared92020-audit/audit.json").read_text())["bodies"]
    rows=[]
    for line in (D/"new.tsv").read_text().splitlines():
        t,k,g,w,source=line.split()
        t,k=int(t),int(k)
        rows.append((t,k))
    assert len(rows)==len(set(rows))==95
    groups=[rows[j:j+6] for j in range(0,len(rows),6)]
    out=D/"bridge"
    out.mkdir(exist_ok=True)
    for part,group in enumerate(groups):
        lines=["import Shared92020Glue",f"import SharedPart{part}",
               f"namespace Fto.Construct23.Shared92115Bridge.Part{part}",
               "open Fto Fto.Fibre Fto.Construct23.Shared92020Glue",
               "set_option maxHeartbeats 8000000"]
        for t,k in group:
            idx=11520*t+k
            prefix=f"Fto.Construct23.SharedTrial.Part{part}"
            lines += [
                f"private theorem align{idx} : {prefix}.s{idx} = join body{t} (corner ⟨{k}, by decide⟩) := by",
                "  funext p",
                f"  have h : ∀ q : Site, {prefix}.s{idx} q = join body{t} (corner ⟨{k}, by decide⟩) q := by",
                "    decide +kernel",
                "  exact h p",
                f"theorem linked{idx} : within (join body{t} (corner ⟨{k}, by decide⟩)) 23 := by",
                f"  rw [← align{idx}]",
                f"  exact {prefix}.receipt{idx}"]
        lines += [f"#print axioms linked{11520*group[0][0]+group[0][1]}",
                  f"end Fto.Construct23.Shared92115Bridge.Part{part}"]
        (out/f"BridgePart{part}.lean").write_text("\n".join(lines)+"\n")
    remaining=defaultdict(list)
    for line in (D/"holes.tsv").read_text().splitlines()[1:]:
        t,k,*_=line.split()
        remaining[int(t)].append(int(k))
    lines=["import Shared92020Glue","import Shared92020Masks","import FixedBodyCriterion"]
    lines += [f"import BridgePart{j}" for j in range(len(groups))]
    lines += ["namespace Fto.Construct23.Shared92115Bridge",
              "open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion",
              "open Fto.Construct23.Shared92020Glue Fto.Construct23.Shared92020Masks",
              "set_option maxHeartbeats 30000000", "set_option maxRecDepth 8192"]
    for t in range(8):
        ks=[k for u,k in rows if u==t]
        lines += [f"def added{t} : List Nat := ["+",".join(map(str,ks))+"]",
                  f"def remaining{t} : List Nat := ["+",".join(map(str,remaining[t]))+"]",
                  f"theorem partitionDelta{t} : (holes{t}.filter (fun k => !(added{t}.contains k))) = remaining{t} := by decide +kernel",
                  f"theorem addedSubset{t} : ∀ k ∈ added{t}, k ∈ holes{t} := by decide +kernel",
                  f"theorem delta{t} (i : Fin 11520) (h : i.val ∈ added{t}) :",
                  f"    within (join body{t} (corner i)) 23 := by"]
        if not ks:
            lines += [f"  simp [added{t}] at h"]
        else:
            lines += [f"  have choices : "+" ∨ ".join(f"i.val = {k}" for k in ks)+":= by",
                      f"    simpa only [added{t}, List.mem_cons, List.not_mem_nil, or_false] using h",
                      "  rcases choices with "+" | ".join("h" for _ in ks)]
            for k in ks:
                part=rows.index((t,k))//6
                idx=11520*t+k
                lines += [f"  · have e : i = ⟨{k}, by decide⟩ := Fin.ext h",
                          "    subst i",
                          f"    exact Part{part}.linked{idx}"]
        lines += [f"theorem criterion{t} (bs : List (RangeBatch body{t} 23))",
                  f"    (shape : rangeShape bs = plan{t}) :",
                  f"    (∀ i : Fin 11520, i.val ∈ remaining{t} → legal (join body{t} (corner i)) →",
                  f"       within (join body{t} (corner i)) 23) ↔",
                  f"    ∀ s, legal s → sameBase s body{t} → within s 23 := by",
                  f"  apply deltaCriterion body{t} bs holes{t} (added{t}) (remaining{t})",
                  "  · intro i",
                  f"    have hit : (mask{t}).testBit i.val = true ↔ rangeHit bs i := by",
                  "      rw [rangeHit_shape, shape]",
                  f"      exact planned{t} i.val",
                  f"    rw [← partition{t} i]",
                  f"    cases h : (mask{t}).testBit i.val <;> simp_all",
                  f"  · decide +kernel",
                  f"  · intro i hi _",
                  f"    exact delta{t} i hi"]
    lines += ["#print axioms criterion1","end Fto.Construct23.Shared92115Bridge"]
    (out/"Criteria.lean").write_text("\n".join(lines)+"\n")
if __name__=="__main__": main()
