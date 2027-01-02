import VariableCheckerAnchor
import VariableCheckerScores8Data

/-! Eight conserved physical triple sums separate a larger bank of
    independently priced checkerboard anchors. -/
namespace Fto.Construct23.VariableCheckerScores8
open Fto Fto.Algebra Fto.Construct23.VariableCheckerAnchor
open Fto.Construct23.FullBPhysical Fto.Construct23.ArrivalUnion
open Fto.Construct23.VariableCheckerScores8Data

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def triples : List (List Nat) :=
  [[36,37,38],[39,40,41],[42,43,44],[51,52,53],
   [24,26,32],[25,27,35],[28,31,33],[29,30,34]]

def site (t : Fin 8) (i : Fin 3) : Site :=
  Fin.ofNat 60 (((triples.getD t.val []).getD i.val 0))

def part (s : State) (t : Fin 8) : Nat :=
  s (site t 0) + s (site t 1) + s (site t 2)

private theorem cycle : ∀ (m : Shift) (t : Fin 8),
    (src (move m) (site t 0) = site t 0 ∧ src (move m) (site t 1) = site t 1 ∧
      src (move m) (site t 2) = site t 2) ∨
    (src (move m) (site t 0) = site t 1 ∧ src (move m) (site t 1) = site t 2 ∧
      src (move m) (site t 2) = site t 0) ∨
    (src (move m) (site t 0) = site t 2 ∧ src (move m) (site t 1) = site t 0 ∧
      src (move m) (site t 2) = site t 1) := by
  decide +kernel

theorem part_step (s : State) (m : Shift) (t : Fin 8) :
    part (step s (move m)) t = part s t := by
  rcases cycle m t with h | h | h
  all_goals
    change s (src (move m) (site t 0)) + s (src (move m) (site t 1)) +
      s (src (move m) (site t 2)) = _
    rw [h.1, h.2.1, h.2.2]
    unfold part
    omega

def code (s : State) : Nat :=
  (List.finRange 8).foldr (fun t n => part s t + 256*n) 0

theorem code_step (s : State) (m : Shift) : code (step s (move m)) = code s := by
  unfold code
  simp only [part_step]

theorem code_word (s : State) (w : List Shift) :
    code (run s (w.map move)) = code s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change code (run (step s (move m)) (w.map move)) = code s
    exact (ih _).trans (code_step s m)

def prefixWord (i : Fin 105) : List Move := prefixes.getD i.val []

private theorem prefix_length : ∀ i : Fin 105, (prefixWord i).length ≤ 2 := by
  decide +kernel

private theorem codes_length : codes.length = 105 := by decide +kernel
private theorem codes_nodup : codes.Nodup := by decide +kernel

private theorem codes_link : ∀ i : Fin 105,
    code (run solved (prefixWord i)) = codes.getD i.val 0 := by
  decide +kernel

private theorem prefix_separate {i j : Fin 105}
    (h : code (run solved (prefixWord i)) = code (run solved (prefixWord j))) :
    i = j := by
  have he : codes.getD i.val 0 = codes.getD j.val 0 :=
    (codes_link i).symm.trans (h.trans (codes_link j))
  have hi : i.val < codes.length := by rw [codes_length]; exact i.isLt
  have hj : j.val < codes.length := by rw [codes_length]; exact j.isLt
  have he' : codes[i.val] = codes[j.val] := by
    simpa [List.getD, List.getElem?_eq_getElem hi, List.getElem?_eq_getElem hj] using he
  exact Fin.ext ((codes_nodup.getElem_inj).mp he')

private theorem solved_goal : goal solved :=
  ⟨0, funext (by decide +kernel : ∀ i : Site, solved i =
    solved (Fin.ofNat 60 (readSite (frameRow 0) i)))⟩

private theorem prefix_cost (i : Fin 105) : within (run solved (prefixWord i)) 2 := by
  refine ⟨back (prefixWord i), ?_, ?_⟩
  · rw [back_length]
    exact prefix_length i
  · rw [ArrivalUnion.undo]
    exact solved_goal

noncomputable def anchor (i : Fin 105) : Anchor 2 :=
  ⟨run solved (prefixWord i), ⟨prefixWord i,rfl⟩, prefix_cost i⟩

theorem anchor_separate {i j : Fin 105} (h : code (anchor i).val = code (anchor j).val) :
    i = j := prefix_separate h

noncomputable def image (z : Fin 105 × (Shell.Index × Edge)) : State :=
  point (anchor z.1) z.2.1 z.2.2

theorem image_injective : Function.Injective image := by
  rintro ⟨i,c,e⟩ ⟨j,d,f⟩ h
  have hij : i = j := by
    apply prefix_separate
    have hh := congrArg code h
    change code (run (anchor i).val ((wordAt c e).map move)) =
      code (run (anchor j).val ((wordAt d f).map move)) at hh
    rw [code_word, code_word] at hh
    exact hh
  subst j
  have hh := point_injective (anchor i) (show
    point (anchor i) (c,e).1 (c,e).2 = point (anchor i) (d,f).1 (d,f).2 from h)
  exact congrArg (fun x => (i,x)) hh

theorem image_spec (z : Fin 105 × (Shell.Index × Edge)) :
    legal (image z) ∧ within (image z) 13 :=
  ⟨point_legal _ _ _, point_cost _ _ _⟩

theorem index_count : 105 * (11520 * 81) = 97977600 := by decide

#print axioms code_word
#print axioms image_injective
#print axioms image_spec
end Fto.Construct23.VariableCheckerScores8
