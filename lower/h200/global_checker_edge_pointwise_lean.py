"""Generate kernel-checked pointwise edge-only seed certificates."""
import argparse
import json
from pathlib import Path

from model import identity,play,require

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    rows=json.loads((HERE/"edge_kernel_short.json").read_text())
    seeds=[]
    for r in rows:
        w=[int(c,16) for c in r["scramble"]]
        g=play(identity,w)
        if len(w)==12 and g[:24]==identity[:24] and g[36:]==identity[36:]:
            require(g[24:36]==bytes(r["edges"]),"edge action")
            seeds.append(w)
    require(len(seeds)==1416 and len({tuple(w) for w in seeds})==len(seeds),"seed count")
    out=['''import Fto.Lower.EdgeConjugation

/-! Concrete twelve-turn pointwise edge-only seeds. -/
namespace Fto.Lower.EdgeConjugation
open Fto Fto.LocalMoveRelations Fto.Lower.CenterThreeCorrection

def Pointwise (w : List Move) : Prop :=
  w.length = 12 ∧ ∀ i : Site, ¬ isEdge i → address w i = i

instance (w : List Move) : Decidable (Pointwise w) := inferInstanceAs
  (Decidable (w.length = 12 ∧ ∀ i : Site, ¬ isEdge i → address w i = i))

''']
    blocks=[seeds[i:i+20] for i in range(0,len(seeds),20)]
    for j,block in enumerate(blocks):
        out.append(f"def seedBlock{j} : List (List Move) := [\n")
        for k,w in enumerate(block):
            out.append("  ["+", ".join(map(str,w))+"]"+("," if k+1<len(block) else "")+"\n")
        out.append(f"""]

set_option maxHeartbeats 80000000 in
set_option maxRecDepth 10000 in
theorem seedChecked{j} : ∀ w ∈ seedBlock{j}, Pointwise w := by
  decide +kernel

""")
    out.append("def seedBlocks : List (List (List Move)) := ["+
               ", ".join(f"seedBlock{i}" for i in range(len(blocks)))+"]\n")
    out.append("""def seeds : List (List Move) := seedBlocks.flatten

theorem seedBlocks_valid : ∀ b ∈ seedBlocks, ∀ w ∈ b, Pointwise w := by
  intro b hb
  simp only [seedBlocks, List.mem_cons, List.not_mem_nil, or_false] at hb
  rcases hb with """)
    out.append(" | ".join(["rfl"]*len(blocks))+"\n")
    for j in range(len(blocks)):out.append(f"  · exact seedChecked{j}\n")
    out.append("""
theorem seeds_valid {w : List Move} (hw : w ∈ seeds) : Pointwise w := by
  obtain ⟨b, hb, hw⟩ := List.mem_flatten.mp hw
  exact seedBlocks_valid b hb w hw

theorem seed_count : seeds.length = 1416 := by decide +kernel

/-- Conjugation by any five moves yields an edge-only scramble within 22 turns. -/
theorem seed_conjugate (g w : List Move) (hw : w ∈ seeds)
    (hg : g.length ≤ 5) :
    (g ++ w ++ reverseScramble g).length ≤ 22 ∧
      ∀ i : Site, ¬ isEdge i → address (g ++ w ++ reverseScramble g) i = i := by
  have h := seeds_valid hw
  constructor
  · rw [conjugate_length, h.1]
    omega
  · exact conjugate_only g w h.2

#print axioms seeds_valid
#print axioms seed_count
#print axioms seed_conjugate
end Fto.Lower.EdgeConjugation
""")
    a.output.write_text("".join(out))

if __name__=="__main__":main()
