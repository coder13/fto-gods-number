import Fto.Model

/-! Symmetry transport for the native FTO move and goal definitions. -/
namespace Fto.Lower.FTOSymmetryTransport
open Fto

theorem run_map (image : State → State) (turn : Move → Move)
    (commute : ∀ s m, image (step s m) = step (image s) (turn m))
    (s : State) (w : List Move) :
    run (image s) (w.map turn) = image (run s w) := by
  induction w generalizing s with
  | nil => rfl
  | cons m ms ih =>
    change run (step (image s) (turn m)) (ms.map turn) =
      image (run (step s m) ms)
    rw [← commute]
    exact ih (step s m)

theorem within_map (image : State → State) (turn : Move → Move)
    (commute : ∀ s m, image (step s m) = step (image s) (turn m))
    (goals : ∀ s, goal s → goal (image s))
    {s : State} {n : Nat} (h : within s n) : within (image s) n := by
  obtain ⟨w, hw, hg⟩ := h
  refine ⟨w.map turn, by simpa using hw, ?_⟩
  rw [run_map image turn commute]
  exact goals _ hg

/-- An inverse symmetry transfers the absence of bounded solutions. -/
theorem within_iff (image back : State → State) (turn backTurn : Move → Move)
    (commute : ∀ s m, image (step s m) = step (image s) (turn m))
    (backCommute : ∀ s m, back (step s m) = step (back s) (backTurn m))
    (roundTrip : ∀ s, back (image s) = s)
    (goals : ∀ s, goal s → goal (image s))
    (backGoals : ∀ s, goal s → goal (back s))
    (s : State) (n : Nat) : within (image s) n ↔ within s n := by
  constructor
  · intro h
    have h' := within_map back backTurn backCommute backGoals h
    rwa [roundTrip] at h'
  · exact within_map image turn commute goals

#print axioms within_iff
end Fto.Lower.FTOSymmetryTransport
