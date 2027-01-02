import VariableCheckerAnchor

/-! A concrete multi-anchor family separated by a conserved physical
    score. The score is an ordinary sum on a three-site orbit. -/
namespace Fto.Construct23.VariableCheckerScores
open Fto Fto.Algebra Fto.Construct23.VariableCheckerAnchor
open Fto.Construct23.FullBPhysical Fto.Construct23.ArrivalUnion

def site (i : Fin 3) : Site := Fin.ofNat 60 (36 + i.val)
def score (s : State) := s (site 0) + s (site 1) + s (site 2)

private theorem cycle : ∀ m : Shift,
    (src (move m) (site 0) = site 0 ∧ src (move m) (site 1) = site 1 ∧
      src (move m) (site 2) = site 2) ∨
    (src (move m) (site 0) = site 1 ∧ src (move m) (site 1) = site 2 ∧
      src (move m) (site 2) = site 0) ∨
    (src (move m) (site 0) = site 2 ∧ src (move m) (site 1) = site 0 ∧
      src (move m) (site 2) = site 1) := by
  decide +kernel

theorem score_step (s : State) (m : Shift) : score (step s (move m)) = score s := by
  rcases cycle m with h | h | h
  all_goals
    change s (src (move m) (site 0)) + s (src (move m) (site 1)) +
      s (src (move m) (site 2)) = _
    rw [h.1, h.2.1, h.2.2]
    unfold score
    omega

theorem score_word (s : State) (w : List Shift) :
    score (run s (w.map move)) = score s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change score (run (step s (move m)) (w.map move)) = score s
    exact (ih _).trans (score_step s m)

def prefixWord (i : Fin 13) : List Move :=
  ([[],[3,0,4],[4],[4,6],[6],[11,6],[3,4],[6,3],[3,4,6],
    [3,6],[3],[3,14],[12,3]] : List (List Move)).getD i.val []

private theorem solved_goal : goal solved :=
  ⟨0, funext (by decide +kernel : ∀ i : Site, solved i =
    solved (Fin.ofNat 60 (readSite (frameRow 0) i)))⟩

private theorem prefix_cost (i : Fin 13) : within (run solved (prefixWord i)) 3 := by
  refine ⟨back (prefixWord i), ?_, ?_⟩
  · rw [back_length]
    exact (by decide +kernel : ∀ j : Fin 13, (prefixWord j).length ≤ 3) i
  · rw [ArrivalUnion.undo]
    exact solved_goal

noncomputable def anchor (i : Fin 13) : Anchor 3 :=
  ⟨run solved (prefixWord i), ⟨prefixWord i,rfl⟩, prefix_cost i⟩

private theorem anchor_score (i : Fin 13) : score (anchor i).val = 108 + i.val := by
  exact (by decide +kernel :
    ∀ j : Fin 13, score (run solved (prefixWord j)) = 108 + j.val) i

noncomputable def image (z : Fin 13 × (Shell.Index × Edge)) : State :=
  point (anchor z.1) z.2.1 z.2.2

theorem image_injective : Function.Injective image := by
  rintro ⟨i,c,e⟩ ⟨j,d,f⟩ h
  have hij : i = j := by
    apply Fin.ext
    have hh := congrArg score h
    change score (run (anchor i).val ((wordAt c e).map move)) =
      score (run (anchor j).val ((wordAt d f).map move)) at hh
    rw [score_word, score_word, anchor_score, anchor_score] at hh
    omega
  subst j
  have hh := point_injective (anchor i) (show
    point (anchor i) (c,e).1 (c,e).2 = point (anchor i) (d,f).1 (d,f).2 from h)
  exact congrArg (fun x => (i,x)) hh

theorem image_spec (z : Fin 13 × (Shell.Index × Edge)) :
    legal (image z) ∧ within (image z) 14 :=
  ⟨point_legal _ _ _, point_cost _ _ _⟩

theorem index_count : 13 * (11520 * 81) = 12130560 := by decide

#print axioms score_word
#print axioms image_injective
#print axioms image_spec
end Fto.Construct23.VariableCheckerScores
