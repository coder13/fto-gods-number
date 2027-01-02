import Fto.Lower.GlobalFamily

/-! A short solution for every corner assignment at one body also covers
a neighbourhood of that body. No corner search is needed in that neighbourhood. -/
namespace Fto.Lower.GlobalRadius
open Fibre Sliced GlobalFamily

def Nearby (base : State) (radius : Nat) (s : State) : Prop :=
  ∃ (prefixPath : List Move) (t : State), prefixPath.length ≤ radius ∧
    Orbit.From (fun b => b = base) t ∧ sameBase (run s prefixPath) t

theorem cover {n r : Nat} (base : State) (bound : ∀ p, base p < 60)
    (goals : Nat) (moves : List Nat)
    (valid : good ⟨11520, rows base, goals, moves⟩ = true)
    (budget : moves.length ≤ n)
    {s : State} (hs : legal s) (near : Nearby base r s) : within s (r+n) := by
  obtain ⟨p,t,hp,ht,h⟩ := near
  apply prepend (u:=p) (n:=n) _ (Nat.add_le_add_right hp n)
  apply Fibre.reduce (B := fun b => b = base)
    (C := fun c => ∃ i, corner i = c) (n := n) table
    (by intro b hb; subst b; exact bound)
    (fun b hb c hc => ?_) ht h (legal_run hs p)
  subst b
  obtain ⟨i,rfl⟩ := hc
  rw [← lane_eq base bound i]
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at valid
  exact weaken (replayBound ⟨11520, rows base, goals, moves⟩ valid.2 i) budget

#print axioms cover

/-- One of the 191 remaining representatives for a three-turn radius.
This concrete improvement does not establish a uniform 20-turn bound. -/
def anchor444 : State := readSite 0x2b2b2b2a28272529262a28272a2827252926252926242424232221201f1e1d1c1b1a1918060507020602040001070503000305060701040204010300

set_option maxHeartbeats 50000000 in
theorem shorter444 : within (join anchor444 (corner 444)) 20 := by
  refine ⟨[7,4,3,4,3,1,3,9,8,4,3,15,9,12,1,0,6,7,14,15], by decide, 0, ?_⟩
  funext i
  revert i
  decide +kernel

#print axioms shorter444
end Fto.Lower.GlobalRadius
