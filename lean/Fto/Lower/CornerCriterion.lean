import Fto.Lower.Check

namespace Fto.Lower.CornerCriterion
open Orbit

/-- The same solved frame must work for all 24 corner stickers. -/
def aligned (s : State) := ∃ r : Fin 12, corners s = corners (frame r)

set_option maxHeartbeats 5000000 in
/-- Physical U' D, encoded as native [2,3], has distance exactly two. -/
theorem opposite_pair :
    let s := run solved [2,3]
    legal s ∧ aligned s ∧ within s 2 ∧ ¬ within s 1 := by
  let w : List Move := [2,3]
  let pass := fun (_ : Nat) (_ : State) => true
  let out := fun (_ : State) => false
  have checked : audit pass out 1 (body (run solved w)) [] = true := by decide +kernel
  have safe : Safe (fun n b => pass n b = true) := fun _ _ => rfl
  refine ⟨⟨w,rfl⟩,⟨8,funext ?_⟩,⟨undo w,by decide +kernel,0,?_⟩,fun h => ?_⟩
  · change ∀ i, corners (run solved w) i = corners (frame 8) i
    decide +kernel
  · have e : solved = frame 0 :=
      funext (by decide +kernel : ∀ i, solved i = frame 0 i)
    exact (run_undo solved w).trans e
  · exact Bool.false_ne_true (tree_complete safe (audit_sound checked) ((batch_iff rfl 1).mp h))

private def sample (s : State) := (s 0,s 4,s 21)

set_option maxHeartbeats 12000000 in
private theorem separated : ∀ r : Fin 12, ∀ m : Move, ∀ t : Fin 12,
    sample (step (corners (frame r)) m) ≠ sample (corners (frame t)) := by
  decide +kernel

/-- Two adjacent positions cannot both have aligned corners. -/
theorem neighbor {s : State} (h : aligned s) (m : Move) : ¬ aligned (step s m) := by
  obtain ⟨r,hr⟩ := h
  rintro ⟨t,ht⟩
  rw [corners_step, hr] at ht
  exact separated r m t (congrArg sample ht)

/-- If all positions beyond a bound are aligned, every move from any one
of them goes back inside the bound. -/
theorem inward {n : Nat} (all : ∀ s, legal s → ¬ within s n → aligned s)
    {s : State} (hs : legal s) (far : ¬ within s n) (m : Move) :
    within (step s m) n := by
  apply Classical.byContradiction
  intro h
  exact neighbor (all s hs far) m (all _ (legal_run hs [m]) h)

end Fto.Lower.CornerCriterion
