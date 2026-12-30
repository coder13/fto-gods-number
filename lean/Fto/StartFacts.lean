import Fto.DeepDecode
import Fto.Frames

namespace Fto.Physical.DeepUniform
open Algebra Refinement Projection Coverage

variable {u : State} {x : Colours} {ci : Gather} {e : Lift}

theorem startTip (r : Fin 3) (h : r.val < 2) (i : Tip) :
    start u x ci e (tipSite r i) = solved (tipSite r (pullAt ci i)) := by
  have ix : ∀ r : Fin 3, r.val < 2 → ∀ i, (tipSite r i).val < 24 ∧
      sticker (tipSite r i) = r ∧ tip (tipSite r i) = i := by decide +kernel
  obtain ⟨a,b,c⟩ := ix r h i
  rw [start,ite_eq_left a,b,c]

theorem startB (i : Tip) : start u x ci e (tipSite 2 i) = x i := by
  have ix : ∀ i, ¬(tipSite 2 i).val < 24 ∧ ¬edge (tipSite 2 i) ∧
      centre true (tipSite 2 i) ∧ bTip (tipSite 2 i) = i := by decide +kernel
  obtain ⟨a,b,c,d⟩ := ix i
  rw [start,ite_eq_right a,ite_eq_right b,ite_eq_left c,d]

theorem startRing (q : Site) (h : edge q ∨ centre false q) :
    start u x ci e q = OneSide.shift u e q := by
  have ix : ∀ q : Site, edge q ∨ centre false q → ¬q.val < 24 ∧ ¬centre true q := by
    decide +kernel
  obtain ⟨a,b⟩ := ix q h
  rw [start,ite_eq_right a,ite_eq_right b]
  split
  · rfl
  · rw [OneSide.shift,ite_eq_right ‹_›]

theorem startBalanced (h : legal (start u x ci e)) : balanced x := by
  have he : bColours (start u x ci e) = x := funext startB
  rw [← he]
  exact balancedB (toFrame ⟨_,h,.start rfl⟩)

/-- Legality identifies the decoded pullback with the physical cursor.
A failed lookup would collide with the first tip's lookup. -/
theorem ciPull (hs : legal (start u x ci e)) (i : Tip) : ci (pullAt ci i) = i := by
  obtain ⟨w,hw⟩ := hs
  have push (j : Tip) : (Cursor.fromSolved w).push (pullAt ci j) = j := by
    have unique : ∀ a b, solved (tipSite 0 a) = solved (tipSite 0 b) →
        solved (tipSite 1 a) = solved (tipSite 1 b) → a = b := by decide +kernel
    have hc := Cursor.correct solved w j
    rw [hw,startTip 0 (by decide),startTip 1 (by decide)] at hc
    have eq : pullAt ci j = (Cursor.fromSolved w).pull j := unique _ _ hc.1 hc.2.1
    rw [eq,Cursor.left]
  have first : pullAt ci (ci 0) = 0 := by
    change ((0 :: (List.finRange 12).tail).find? (fun k => ci k == ci 0)).getD 0 = 0
    simp
  cases eq : (List.finRange 12).find? (fun k => ci k == i) with
  | some k =>
    have hk := List.find?_some eq
    rw [pullAt,eq]
    exact beq_iff_eq.mp hk
  | none =>
    have hi : pullAt ci i = 0 := by rw [pullAt,eq]; rfl
    rw [hi]
    exact (push (ci 0)).symm.trans (by rw [first,← hi]; exact push i)

end Fto.Physical.DeepUniform
