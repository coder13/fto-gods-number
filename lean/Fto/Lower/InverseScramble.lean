import Fto.Lower.Batch

/-! A normalized scramble and its inverse each have a replayable solution.
This does not assert a well-defined inverse on coloured states. -/
namespace Fto.Lower.InverseScramble
open Fto

theorem solved_goal : goal solved := by
  refine ⟨0, ?_⟩
  exact funext (by decide +kernel : ∀ i : Site,
    solved i = solved (Fin.ofNat 60 (readSite (frameRow 0) i)))

theorem certificate (w : List Move) : within (run solved w) w.length := by
  refine ⟨undo w, ?_, ?_⟩
  · simp [undo_length]
  · rw [run_undo]
    exact solved_goal

/-- A solution ending at the fixed solved frame can be used in either direction. -/
theorem reverse_solution {s : State} (w : List Move) (h : run s w = solved) :
    within s w.length ∧ within (run solved w) w.length :=
  ⟨⟨w, Nat.le_refl _, h ▸ solved_goal⟩, certificate w⟩

end Fto.Lower.InverseScramble
#print axioms Fto.Lower.InverseScramble.certificate
