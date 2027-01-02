import Fto.Fibre

namespace Fto.Lower.FamilyRewrite
open Fibre

def back (u : List Move) := u.reverse.map inverse

theorem cancel (s : State) (u : List Move) : run (run s u) (back u) = s := by
  induction u generalizing s with
  | nil => rfl
  | cons m u ih =>
    change run (run (step s m) u) (back (m :: u)) = _
    rw [show back (m :: u) = back u ++ [inverse m] by simp [back], run_append, ih]
    exact undo_step s m

theorem restore (s : State) (u : List Move) : run (run s (back u)) u = s := by
  have inv : ∀ m, inverse (inverse m) = m := by decide +kernel
  have twice : back (back u) = u := by
    simp [back, List.map_reverse, Function.comp_def, inv]
  have h := cancel s (back u)
  rw [twice] at h
  exact h

theorem preserve {s t : State} (h : sameBase s t) (u : List Move) :
    sameBase (run s u) (run t u) := by
  induction u generalizing s t with
  | nil => exact h
  | cons m u ih =>
    have ok : ∀ a j, 24 ≤ (j : Site).val → 24 ≤ (src a j).val := by decide +kernel
    exact ih (s := step s m) (t := step t m) (fun i hi => h _ (ok m i hi))

/-- A replacement in the middle of a solution can change its starting
corners. It suffices to check the actual arriving centre colours. -/
theorem replaceSegment {s : State} (hs : legal s) (p u v t : List Move)
    (body : sameBase (run s (p ++ u)) (run s (p ++ v)))
    (sol : goal (run s ((p ++ u) ++ t))) :
    let y := run (run s (p ++ u)) (back (p ++ v))
    legal y ∧ sameBase y s ∧ goal (run y ((p ++ v) ++ t)) := by
  have h := preserve body (back (p ++ v))
  rw [cancel] at h
  refine ⟨legal_run (legal_run hs _) _, h, ?_⟩
  rw [run_append, restore, ← run_append]
  exact sol

def a : List Move := [5,11,13,1,7,9]
def b : List Move := [1,15,9,5,3,13]
def c : List Move := [4,0,12,2,4,0]
def d : List Move := [10,4,8,12,10,4]

set_option maxHeartbeats 8000000

theorem examples (s : State) :
    sameBase (run s a) (run s b) ∧ sameBase (run s c) (run s d) := by
  have eq : ∀ i : Site, 24 ≤ i.val →
    src 5 (src 11 (src 13 (src 1 (src 7 (src 9 i))))) =
    src 1 (src 15 (src 9 (src 5 (src 3 (src 13 i))))) ∧
    src 4 (src 0 (src 12 (src 2 (src 4 (src 0 i))))) =
    src 10 (src 4 (src 8 (src 12 (src 10 (src 4 i))))) := by decide +kernel
  exact ⟨fun i hi => congrArg s (eq i hi).1, fun i hi => congrArg s (eq i hi).2⟩

#print axioms replaceSegment
#print axioms examples
end Fto.Lower.FamilyRewrite
