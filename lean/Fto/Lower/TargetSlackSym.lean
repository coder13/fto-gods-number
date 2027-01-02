import Fto.Lower.TargetSlack

/-! A bounded source certificate transports to short extensions and symmetries. -/
namespace Fto.Lower.TargetSlack
open Fto

theorem stepBoundedBack {s : State} (m : Move)
    (h : ∀ i, step s m i < 60) : ∀ i, s i < 60 := by
  intro i
  simpa only [step, undo_src] using h (src (inverse m) i)

theorem runBoundedBack {s : State} (u : List Move)
    (h : ∀ i, run s u i < 60) : ∀ i, s i < 60 := by
  induction u generalizing s with
  | nil => exact h
  | cons m u ih =>
    exact stepBoundedBack m (ih (s := step s m) h)

theorem solvedBounded : ∀ i : Site, solved i < 60 := by decide +kernel

theorem withinBounded {s : State} {n : Nat} (h : within s n) :
    ∀ i, s i < 60 := by
  obtain ⟨w, _, r, hr⟩ := h
  apply runBoundedBack w
  intro i
  rw [hr]
  exact solvedBounded _

theorem runBounded {s : State} (h : ∀ i, s i < 60) (u : List Move) :
    ∀ i, run s u i < 60 := by
  induction u generalizing s with
  | nil => exact h
  | cons m u ih => exact ih (s := step s m) (fun i => h (src m i))

theorem ballSym {s : State} {n : Nat} (h : within s n) (u : List Move)
    (budget : n + u.length ≤ 23) (a : Fto.Symmetry.Index) :
    within (Fto.Symmetry.act a (run s u)) 23 :=
  ballImage h u budget (runBounded (withinBounded h) u) a

end Fto.Lower.TargetSlack
#print axioms Fto.Lower.TargetSlack.ballSym
