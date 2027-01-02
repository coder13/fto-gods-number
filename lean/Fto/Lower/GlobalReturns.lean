import Fto.Lower.GlobalRadius

/-! One packed verification gives a different usable radius for each
corner assignment. Bytes outside the turn alphabet cost no moves. -/
namespace Fto.Lower.GlobalReturns
open Sliced

def cost (i : Nat) : List Nat → Nat
  | [] => 0
  | x :: xs => if byte x i < 16 then 1 + cost i xs else cost i xs

private theorem pay {n : Nat} (i : Fin n) (s : Rows) (w : List Nat)
    (end_ok : within (lane (w.foldl (turn n) s) i.val) 0) :
    within (lane s i.val) (cost i.val w) := by
  induction w generalizing s with
  | nil => exact end_ok
  | cons x xs ih =>
    have h := ih (turn n s x) end_ok
    rw [advance i.isLt] at h
    rw [cost]
    split
    next he =>
      rw [ite_eq_left he] at h
      exact prepend (u := [Fin.ofNat 16 (byte x i.val)]) h (Nat.le_refl _)
    next he =>
      rw [ite_eq_right he] at h
      exact h

theorem exactCost (b : Batch) (good_b : good b = true) (i : Fin b.count) :
    within (lane b.start i.val) (cost i.val b.words) := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at good_b
  apply pay i
  exact replayBound ⟨b.count, b.words.foldl (turn b.count) b.start, b.frames, []⟩ good_b.2 i

/-- A route may pass through a conjugate of any individual row. -/
theorem viaRow (b : Batch) (good_b : good b = true) (i : Fin b.count)
    {s : State} (p : List Move)
    (hit : Orbit.From (fun t => t = lane b.start i.val) (run s p))
    (budget : p.length + cost i.val b.words ≤ 23) : within s 23 := by
  apply prepend (u := p) _ budget
  apply Orbit.expand _ _ hit
  intro t ht
  change t = lane b.start i.val at ht
  rw [ht]
  exact exactCost b good_b i

#print axioms viaRow
end Fto.Lower.GlobalReturns
