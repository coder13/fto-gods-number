import Fto.Lower.CenterThree

namespace Fto.Lower.CenterThreeCorrection

open Fto.LocalMoveRelations Fto.Lower.CenterThree

def reverseScramble (w : List Move) : List Move := (w.map inverse).reverse

theorem reverse_length (w : List Move) : (reverseScramble w).length = w.length := by
  simp [reverseScramble]

theorem undo_run (s : State) (w : List Move) :
    run (run s w) (reverseScramble w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    have hr : reverseScramble (m :: w) = reverseScramble w ++ [inverse m] := by
      simp [reverseScramble]
    change run (run (step s m) w) (reverseScramble (m :: w)) = s
    rw [hr, run_append, ih]
    exact undo_step s m

theorem solved_goal : goal solved := by
  have h : ∀ i : Site, Fin.ofNat 60 (readSite (frameRow 0) i) = i := by
    decide +kernel
  exact ⟨0, funext fun i => (congrArg solved (h i)).symm⟩

/-- A prefix reaching any certified pure center three-cycle can be undone in
at most twelve additional turns. The prefix may move any of the pieces. -/
theorem correct_after {s : State} (u : List Move) (t : Site × Site × Site)
    (ht : t ∈ triples sitesA ++ triples sitesB)
    (hm : run s u = fun i => solved (cycle t i))
    (hu : u.length ≤ 11) : within s 23 := by
  obtain ⟨w, hw, ha⟩ := three_cycle t ht
  have hs : run solved w = fun i => solved (cycle t i) := by
    funext i
    rw [run_apply, ha]
  have he : run s u = run solved w := hm.trans hs.symm
  refine ⟨u ++ reverseScramble w, ?_, ?_⟩
  · rw [List.length_append, reverse_length]
    omega
  · rw [run_append, he, undo_run]
    exact solved_goal

#print axioms correct_after
end Fto.Lower.CenterThreeCorrection
