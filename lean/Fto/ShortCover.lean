import Fto.Destinations

/- The only terminal labels used by the second distance table. A descent
need not lower the distance to the set of all 27 labels. -/
namespace Fto.Physical.ShortCover
open Projection

def selected (j : Label) : Prop := (526334 : Nat).testBit j.val = true

theorem labels : ∀ j, selected j ↔ (1 ≤ j.val ∧ j.val ≤ 10) ∨ j.val = 19 := by
  unfold selected
  decide +kernel

structure Table where
  rep : Slot → Projection.Class
  rank : Slot → Fin 12

/-- This is an interface to an external check. Arbitrary ties and duplicate
representatives are allowed. Only descent through ten is used. -/
structure Descent (t : Table) : Prop where
  zero : ∀ q, (t.rank q).val = 0 → ∃ j, selected j ∧ t.rep q = target j
  drop : ∀ q, 0 < (t.rank q).val → (t.rank q).val ≤ 10 →
    ∃ r, neighbor (t.rep q) (t.rep r) ∧ (t.rank r).val < (t.rank q).val

def Entry (s : State) : Prop := ∃ b j, selected j ∧ canon (b,s) = target j

theorem route {t : Table} (h : Descent t) (q : Slot)
    (low : (t.rank q).val ≤ 10) (b : Side) (s : State)
    (eq : canon (b,s) = t.rep q) :
    ∃ w : List Move, w.length ≤ (t.rank q).val ∧ Entry (run s w) := by
  by_cases z : (t.rank q).val = 0
  · obtain ⟨j,hj,hq⟩ := h.zero q z
    exact ⟨[], Nat.zero_le _, b, j, hj, eq.trans hq⟩
  obtain ⟨r,edge,lt⟩ := h.drop q (by omega) low
  rw [← eq] at edge
  obtain ⟨m,hm⟩ := liftClass edge
  obtain ⟨w,hw,hit⟩ := route h r (by omega) b (step s m) hm
  exact ⟨m::w, by simp only [List.length_cons]; omega, hit⟩
termination_by (t.rank q).val

/-- Each side must have some representative. When both sides are at
eleven the physical state must be a symmetry image of a replayed start.
These are separate obligations from checking the solution words. -/
structure Join (t : Table) (listed : State → Prop) : Prop where
  covers : ∀ s, legal s → ∀ b, ∃ q, canon (b,s) = t.rep q
  far : ∀ s, legal s → (∀ b, ∃ q, canon (b,s) = t.rep q ∧ (t.rank q).val = 11) →
    Orbit.From listed s

def Finish (n : Nat) := ∀ s, legal s → Entry s → within s n

/-- Uniform finishes are sufficient but can be weakened. A solution
is required only for the starts for which every available entrance
would exceed its own remaining budget. -/
def Residual (n : Nat) (s : State) : Prop :=
  ∀ w : List Move, w.length ≤ 10 → Entry (run s w) →
    ¬within (run s w) (n - w.length)

theorem reduce {t : Table} {listed : State → Prop} (h : Descent t)
    (join : Join t listed) (replay : ∀ s, Orbit.From listed s → within s 29)
    {n : Nat} (bound : 29 ≤ n)
    (repair : ∀ s, legal s → Residual n s →
      (∃ w : List Move, w.length ≤ 10 ∧ Entry (run s w)) → within s n) : upper n := by
  intro s hs
  apply Classical.byContradiction
  intro bad
  have residual : Residual n s := by
    intro w hw _ hit
    exact bad (prepend hit (by omega))
  apply bad
  refine weaken (replay s (join.far s hs ?_)) bound
  intro b
  obtain ⟨q,eq⟩ := join.covers s hs b
  by_cases low : (t.rank q).val ≤ 10
  · obtain ⟨w,hw,entry⟩ := route h q low b s eq
    exact False.elim (bad (repair s hs residual ⟨w, by omega, entry⟩))
  exact ⟨q,eq,by omega⟩

/-- A uniform short-family bound of 21, 20 or 19 would suffice for
31, 30 or 29 respectively. No such bound is assumed unconditionally. -/
theorem uniform {t : Table} {listed : State → Prop} (h : Descent t)
    (join : Join t listed) (replay : ∀ s, Orbit.From listed s → within s 29)
    {k : Nat} (low : 19 ≤ k) (finish : Finish k) : upper (10+k) := by
  refine reduce h join replay (by omega) ?_
  rintro s hs _ ⟨w,hw,entry⟩
  exact prepend (finish _ (legal_run hs w) entry) (by omega)

end Fto.Physical.ShortCover
