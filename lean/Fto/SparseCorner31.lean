import Fto.Fibre
import Fto.Mixed31

namespace Fto.SparseCorner31
open Fibre

/- The base may have dummy corners. Each element of xs supplies only its
first 24 labels. Overestimates and duplicate exceptions are harmless. -/
def Terminal (b : State) (fuel : Nat) (xs : List State) : Prop :=
  ∀ s, legal s → sameBase s b →
    within s fuel ∨ ∃ c ∈ xs, sameCorners s c

def back (w : List Move) (c : State) : State := run c (w.reverse.map inverse)
def pull (b : State) (w : List Move) (c : State) : State := join b (back w c)

private theorem separate : ∀ m (i : Site), (src m i).val < 24 ↔ i.val < 24 := by
  decide +kernel

private theorem moveBase {s t : State} (h : sameBase s t) (w : List Move) :
    sameBase (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    apply ih (s := step s m) (t := step t m)
    exact fun i hi => h _ (Nat.le_of_not_gt fun a => (Nat.not_lt_of_le hi) ((separate m i).mp a))

private theorem moveCorners {s t : State} (h : sameCorners s t) (w : List Move) :
    sameCorners (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    apply ih (s := step s m) (t := step t m)
    exact fun i hi => h _ ((separate m i).mpr hi)

private theorem undo (s : State) (w : List Move) : back w (run s w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change back (m :: w) (run (step s m) w) = s
    unfold back at *
    simp only [List.reverse_cons, List.map_append, List.map_cons, List.map_nil, run_append]
    rw [ih]
    exact undo_step s m

/-- Invert only the corner labels of an exceptional landing. The rest
of the start is supplied by the original base, even for a dummy c. -/
theorem identify {s b c : State} {w : List Move} (hb : sameBase s b)
    (hc : sameCorners (run s w) c) : s = pull b w c := by
  have h : sameCorners (back w (run s w)) (back w c) :=
    moveCorners hc (w.reverse.map inverse)
  rw [undo] at h
  funext i
  unfold pull join
  split
  · exact h _ ‹_›
  · exact hb _ (Nat.le_of_not_gt ‹_›)

/-- All omitted corners are covered by the one shared terminal result.
An alternative route is required only on the pulled list. -/
theorem sparse {b : State} {w : List Move} {xs : List State} {fuel n : Nat}
    (db : Terminal (run b w) fuel xs) (cost : w.length + fuel ≤ n)
    (rest : ∀ c ∈ xs, legal (pull b w c) → within (pull b w c) n) :
    ∀ s, legal s → sameBase s b → within s n := by
  intro s hs hb
  rcases db _ (legal_run hs w) (moveBase hb w) with hit | ⟨c,hc,he⟩
  · exact prepend hit cost
  · rw [identify hb he] at hs ⊢
    exact rest c hc hs

/-- The alternate entrance can change face class and budget on every
miss. Its word must already be expressed in the source frame. -/
def rescue (s : State) : Prop :=
  (∃ v : List Move, v.length ≤ 9 ∧ within (run s v) 22) ∨
  (∃ v : List Move, v.length ≤ 10 ∧ within (run s v) 21) ∨
  Orbit.From Sliced.Mixed31.listed s

theorem mixed {b : State} {w : List Move} {xs : List State} {fuel : Nat}
    (db : Terminal (run b w) fuel xs) (cost : w.length + fuel ≤ 31)
    (rest : ∀ c ∈ xs, legal (pull b w c) → rescue (pull b w c)) :
    ∀ s, legal s → sameBase s b → within s 31 := by
  apply sparse db cost
  intro c hc hs
  rcases rest c hc hs with ⟨v,hv,h⟩ | ⟨v,hv,h⟩ | h
  · exact prepend h (by omega)
  · exact prepend h (by omega)
  · exact Sliced.Mixed31.solved _ h

end Fto.SparseCorner31
#print axioms Fto.SparseCorner31.identify
#print axioms Fto.SparseCorner31.mixed
