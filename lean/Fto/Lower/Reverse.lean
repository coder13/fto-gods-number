import Fto.Lower.Batch

/-! Radius filters from a single solved frame and a single first move.
The order on opposite faces need not be preserved by a symmetry. Normalize
the tail *after* changing frame and first move, without touching either. -/
namespace Fto.Lower
open Orbit

/-- The filter may have false positives. Only this direction of stability
on frame descendants is needed. The body projection is applied after act. -/
def Stable (test : State → Prop) :=
  ∀ (k : Generator) (r : Fin 12) (w : List Move),
    test (body (act k (run (frame r) w))) → test (body (run (frame r) w))

/-- Every prefix up to radius d, including the empty one. The first pair
is unrestricted since only the tail is normalized. -/
def Seeded (test : State → Prop) (d : Nat) :=
  test (body (frame 0)) ∧
  ∀ v : List Move, v.length + 1 ≤ d → normal v →
    test (run (body (frame 0)) (0 :: v))

private def toZero : Fin 12 → List Generator
  | 1 => [0,0,1,0]
  | 2 => [0,1,0,0]
  | 3 => [1]
  | 4 => [0,0]
  | 5 => [0,0,1]
  | 6 => [0,1,0]
  | 7 => [1,0,0]
  | 8 => [0]
  | 9 => [1,0,1]
  | 10 => [0,1]
  | 11 => [1,0]
  | _ => []

private def toR : Move → List Generator
  | 1 => [2]
  | 2 => [3,2,2]
  | 3 => [5]
  | 4 => [3,5]
  | 5 => [2,2]
  | 6 => [5,2,2]
  | 7 => [2,3,5]
  | 8 => [4,2]
  | 9 => [2,4,2]
  | 10 => [3,2,2,4,2]
  | 11 => [4,5]
  | 12 => [3,4,5]
  | 13 => [2,2,4,2]
  | 14 => [4,2,3,5]
  | 15 => [2,3,4,5]
  | _ => []

private def rotateBy (gs : List Generator) (r : Fin 12) := gs.foldl (fun a k => rot k a) r
private def moveBy (gs : List Generator) (m : Move) := gs.foldl (fun a k => mv k a) m

private theorem frame_path : ∀ r, rotateBy (toZero r) r = 0 := by decide +kernel
private theorem move_path : ∀ m, rotateBy (toR m) 0 = 0 ∧ moveBy (toR m) m = 0 := by
  decide +kernel

private theorem transport {test : State → Prop} (stable : Stable test)
    (gs : List Generator) (r : Fin 12) (w : List Move)
    (h : test (body (run (frame (rotateBy gs r)) (w.map (moveBy gs))))) :
    test (body (run (frame r) w)) := by
  induction gs generalizing r w with
  | nil => rw [show moveBy [] = id from rfl,List.map_id] at h; exact h
  | cons k gs ih =>
    apply stable k r w
    rw [equiv,show act k (frame r) = frame (rot k r) from funext (correct k r)]
    apply ih
    rw [List.map_map]
    exact h

theorem reverse_complete {test : State → Prop} {d : Nat}
    (stable : Stable test) (seed : Seeded test d)
    (r : Fin 12) (w : List Move) (len : w.length ≤ d) :
    test (body (run (frame r) w)) := by
  apply transport stable (toZero r)
  rw [frame_path]
  generalize he : w.map (moveBy (toZero r)) = u
  have hl : u.length ≤ d := by simpa [← he] using len
  cases u with
  | nil => exact seed.1
  | cons m v =>
    apply transport stable (toR m)
    rw [(move_path m).1,List.map_cons,(move_path m).2]
    obtain ⟨t,short,e,norm⟩ := normalize (step (frame 0) 0) (v.map (moveBy (toR m)))
    simp only [List.length_map] at short
    have ht := seed.2 t (Nat.le_trans (Nat.succ_le_succ short) hl) norm
    rw [← body_run] at ht
    change test (body (run (step (frame 0) 0) t)) at ht
    rw [e] at ht
    exact ht

/-- A negative lookup kills every possible corner completion of b. -/
theorem suffix_hit {test : State → Prop} {d : Nat}
    (stable : Stable test) (seed : Seeded test d)
    {b : State} {r : Fin 12} {w : List Move} (len : w.length ≤ d)
    (h : run b w = body (frame r)) : test b := by
  have ht := reverse_complete stable seed r (undo w) (by simpa [undo_length] using len)
  rw [body_run,← (run_eq b _ w).mp h] at ht
  exact ht

end Fto.Lower
