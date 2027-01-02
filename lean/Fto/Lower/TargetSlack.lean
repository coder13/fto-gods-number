import Fto.Symmetry

/-! A witness with spare turns covers a ball around its starting state. -/
namespace Fto.Lower.TargetSlack
open Fto

theorem move {s : State} {n : Nat} (h : within s n) (m : Move) :
    within (step s m) (n+1) := by
  obtain ⟨w, hw, hg⟩ := h
  refine ⟨inverse m :: w, by simp; omega, ?_⟩
  change goal (run (step (step s m) (inverse m)) w)
  rw [undo_step]
  exact hg

theorem ball {s : State} {n : Nat} (h : within s n) (u : List Move) :
    within (run s u) (n + u.length) := by
  induction u generalizing s n with
  | nil => simpa [run] using h
  | cons m u ih =>
    have hh := ih (move h m)
    change within (run (step s m) u) (n + (m::u).length)
    simpa [List.length_cons, Nat.add_assoc, Nat.add_comm, Nat.add_left_comm] using hh

theorem ball23 {s : State} {n : Nat} (h : within s n) (u : List Move)
    (budget : n + u.length ≤ 23) : within (run s u) 23 :=
  weaken (ball h u) budget

theorem ballImage {s : State} {n : Nat} (h : within s n) (u : List Move)
    (budget : n + u.length ≤ 23) (bounded : ∀ i, run s u i < 60)
    (a : Fto.Symmetry.Index) : within (Fto.Symmetry.act a (run s u)) 23 :=
  Fto.Symmetry.expand bounded (ball23 h u budget) a

end Fto.Lower.TargetSlack
