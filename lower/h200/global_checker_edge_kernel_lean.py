"""Generate concrete Lean certificates for the short visible edge-action bank."""
import argparse
import json
from pathlib import Path

from model import identity, play, require, solved

HERE=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    rows=json.loads((HERE/"edge_kernel_short.json").read_text())
    for row in rows:
        e=row["edges"]; w=row["scramble"]
        require(sorted(e)==list(range(24,36)) and len(w)<=12,"row")
        target=bytearray(solved);target[24:36]=bytes(solved[i] for i in e)
        require(play(solved,[int(c,16) for c in w])==target,"physical replay")
    out=['''import Fto.Lower.CenterThreeCorrection
import Fto.Lower.LocalMoveRelations

/-! Short visible edge actions. All corner and center colours are restored;
center sites need not be fixed pointwise. -/
namespace Fto.Lower.EdgeKernelShort
open Fto Fto.LocalMoveRelations Fto.Lower.CenterThreeCorrection

structure Row where
  edges : List Site
  scramble : List Move
  deriving DecidableEq

def edgeState (e : List Site) : State := fun i =>
  if 24 ≤ i.val ∧ i.val < 36 then solved (e[i.val - 24]?.getD i) else solved i

def Valid (r : Row) : Prop :=
  r.scramble.length ≤ 12 ∧ ∀ i : Site, solved (address r.scramble i) = edgeState r.edges i

instance (r : Row) : Decidable (Valid r) := inferInstanceAs
  (Decidable (r.scramble.length ≤ 12 ∧ ∀ i : Site, solved (address r.scramble i) = edgeState r.edges i))

''']
    blocks=[rows[i:i+20] for i in range(0,len(rows),20)]
    for j,block in enumerate(blocks):
        out.append(f"def block{j} : List Row := [\n")
        for k,r in enumerate(block):
            e=", ".join(map(str,r["edges"]))
            w=", ".join(str(int(c,16)) for c in r["scramble"])
            out.append(f"  ⟨[{e}], [{w}]⟩"+("," if k+1<len(block) else "")+"\n")
        out.append(f"""]

set_option maxHeartbeats 80000000 in
set_option maxRecDepth 10000 in
theorem checked{j} : ∀ r ∈ block{j}, Valid r := by
  decide +kernel

""")
    out.append("def blocks : List (List Row) := ["+", ".join(f"block{i}" for i in range(len(blocks)))+"]\n")
    out.append("""def rows : List Row := blocks.flatten

theorem blocks_valid : ∀ b ∈ blocks, ∀ r ∈ b, Valid r := by
  intro b hb
  simp only [blocks, List.mem_cons, List.not_mem_nil, or_false] at hb
  rcases hb with """)
    out.append(" | ".join(["rfl"]*len(blocks))+"\n")
    for j in range(len(blocks)):out.append(f"  · exact checked{j}\n")
    out.append("""
theorem rows_valid {r : Row} (h : r ∈ rows) : Valid r := by
  obtain ⟨b, hb, hr⟩ := List.mem_flatten.mp h
  exact blocks_valid b hb r hr

/-- Any prefix reaching a certified visible edge state can be completed
within the sum of the prefix and certificate lengths. -/
theorem correct_after {s : State} (r : Row) (hr : r ∈ rows) (u : List Move)
    (hm : run s u = edgeState r.edges) (budget : u.length + r.scramble.length ≤ 23) :
    within s 23 := by
  have hs : run solved r.scramble = edgeState r.edges := by
    funext i
    rw [run_apply]
    exact (rows_valid hr).2 i
  refine ⟨u ++ reverseScramble r.scramble, ?_, ?_⟩
  · rw [List.length_append, reverse_length]
    exact budget
  · rw [run_append, hm, ← hs, undo_run]
    exact solved_goal

#print axioms rows_valid
#print axioms correct_after
end Fto.Lower.EdgeKernelShort
""")
    a.output.write_text("".join(out))


if __name__=="__main__":main()
