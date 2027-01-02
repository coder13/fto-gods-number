import Fto.Lower.Normal

/-! A target-dependent source with a charged access word cannot escape
    the unrestricted normalized-prefix language. -/
namespace Fto.Construct23.ChargedSourceAbsorption
open Fto Fto.Lower

def back : List Move → List Move
  | [] => []
  | m :: u => back u ++ [inverse m]

theorem undo (s : State) (u : List Move) : run (run s u) (back u) = s := by
  induction u generalizing s with
  | nil => rfl
  | cons m u ih =>
    change run (run (step s m) u) (back u ++ [inverse m]) = s
    rw [run_append, ih]
    exact undo_step s m

theorem back_length (u : List Move) : (back u).length = u.length := by
  induction u with
  | nil => rfl
  | cons m u ih => simp [back, ih]

/-- Any source chosen for this target, provided its access is charged,
    can be replaced by a normalized prefix from a goal. -/
theorem absorb {s t : State} {n : Nat} (hs : within s n)
    (u : List Move) (hu : run s u = t) :
    ∃ g w, goal g ∧ w.length ≤ n + u.length ∧ normal w ∧ run g w = t := by
  obtain ⟨v, hv, hg⟩ := hs
  obtain ⟨w, hw, he, hn⟩ := normalize (run s v) (back v ++ u)
  refine ⟨run s v, w, hg, ?_, hn, ?_⟩
  · rw [List.length_append, back_length] at hw
    omega
  · rw [run_append, undo, hu] at he
    exact he

#print axioms absorb
end Fto.Construct23.ChargedSourceAbsorption
