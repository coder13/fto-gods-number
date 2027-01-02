"""Advance the 92115 residual criterion with 24 linked 92151 receipts."""
from pathlib import Path
from collections import defaultdict
D=Path(__file__).with_name("shared92151-delta")
P=D.parent/"shared92139-delta"

def table(path,header=False):
    lines=path.read_text().splitlines()
    return [(int(x[0]),int(x[1])) for x in (l.split() for l in lines[int(header):])]

def main():
    rows=table(D/"new.tsv")
    old=table(P/"holes.tsv",True)
    remaining=table(D/"holes.tsv",True)
    assert len(rows)==len(set(rows))==12
    assert set(rows).isdisjoint(remaining) and set(rows)|set(remaining)==set(old)
    out=D/"bridge"; out.mkdir(exist_ok=True)
    groups=[rows[j:j+6] for j in range(0,len(rows),6)]
    for part,group in enumerate(groups):
        lines=["import Shared92020Glue",f"import Stage3Part{part}",
               f"namespace Fto.Construct23.Shared92151Bridge.Part{part}",
               "open Fto Fto.Fibre Fto.Construct23.Shared92020Glue",
               "set_option maxHeartbeats 8000000"]
        for t,k in group:
            idx=11520*t+k
            prefix=f"Fto.Construct23.SharedStage3Trial.Part{part}"
            lines += [f"private theorem align{idx} : {prefix}.s{idx} = join body{t} (corner ⟨{k}, by decide⟩) := by",
              "  funext p",
              f"  have h : ∀ q : Site, {prefix}.s{idx} q = join body{t} (corner ⟨{k}, by decide⟩) q := by",
              "    decide +kernel","  exact h p",
              f"theorem linked{idx} : within (join body{t} (corner ⟨{k}, by decide⟩)) 23 := by",
              f"  rw [← align{idx}]",f"  exact {prefix}.receipt{idx}"]
        lines += [f"end Fto.Construct23.Shared92151Bridge.Part{part}"]
        (out/f"Stage3Bridge{part}.lean").write_text("\n".join(lines)+"\n")
    lines=["import Shared92139Criteria"]+[f"import Stage3Bridge{j}" for j in range(len(groups))]
    lines += ["namespace Fto.Construct23.Shared92151Bridge",
              "open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion",
              "open Fto.Construct23.Shared92020Glue Fto.Construct23.Shared92020Masks Fto.Construct23.SharedFinalBridge",
              "set_option maxHeartbeats 30000000"]
    for t in range(8):
        ks=[k for u,k in rows if u==t]
        rem=[k for u,k in remaining if u==t]
        lines += [f"def added{t} : List Nat := ["+",".join(map(str,ks))+"]",
                  f"def remaining{t} : List Nat := ["+",".join(map(str,rem))+"]",
                  f"theorem partition{t} : (SharedFinalBridge.remaining{t}.filter (fun k => !(added{t}.contains k))) = remaining{t} := by decide +kernel",
                  f"theorem subset{t} : ∀ k ∈ added{t}, k ∈ SharedFinalBridge.remaining{t} := by decide +kernel",
                  f"theorem delta{t} (i : Fin 11520) (h : i.val ∈ added{t}) : within (join body{t} (corner i)) 23 := by"]
        if not ks: lines += [f"  simp [added{t}] at h"]
        else:
            lines += [f"  have choices : "+" ∨ ".join(f"i.val = {k}" for k in ks)+":= by",
                      f"    simpa only [added{t}, List.mem_cons, List.not_mem_nil, or_false] using h",
                      ("  have hEq := choices" if len(ks)==1 else "  rcases choices with "+" | ".join("h" for _ in ks))]
            for k in ks:
                part=rows.index((t,k))//6
                if len(ks)==1:
                    lines += [f"  have e : i = ⟨{k}, by decide⟩ := Fin.ext hEq","  subst i",
                              f"  exact Part{part}.linked{11520*t+k}"]
                else:
                    lines += [f"  · have e : i = ⟨{k}, by decide⟩ := Fin.ext h","    subst i",
                              f"    exact Part{part}.linked{11520*t+k}"]
        lines += [f"theorem criterion{t} (bs : List (RangeBatch body{t} 23)) (shape : rangeShape bs = plan{t}) :",
                  f"    (∀ i : Fin 11520, i.val ∈ remaining{t} → legal (join body{t} (corner i)) → within (join body{t} (corner i)) 23) ↔",
                  f"    ∀ s, legal s → sameBase s body{t} → within s 23 := by",
                  f"  constructor",
                  f"  · intro rest",
                  f"    apply (SharedFinalBridge.criterion{t} bs shape).1",
                  f"    intro i hi hl",
                  f"    have split : ∀ k ∈ SharedFinalBridge.remaining{t}, k ∈ added{t} ∨ k ∈ remaining{t} := by decide +kernel",
                  f"    rcases split i.val hi with ha|hr",
                  f"    · exact delta{t} i ha",
                  f"    · exact rest i hr hl",
                  f"  · intro all i hi hl",
                  f"    exact (SharedFinalBridge.criterion{t} bs shape).2 all i (by",
                  f"      have : i.val ∈ SharedFinalBridge.remaining{t} := by",
                  f"        have e := partition{t}",
                  f"        have m : i.val ∈ SharedFinalBridge.remaining{t}.filter (fun k => !(added{t}.contains k)) := e.symm ▸ hi",
                  f"        exact (List.mem_filter.mp m).1",
                  f"      exact this) hl"]
    lines += ["#print axioms criterion4","end Fto.Construct23.Shared92151Bridge"]
    (out/"Criteria.lean").write_text("\n".join(lines)+"\n")
if __name__=="__main__": main()
