import Fto.Lower.FamilyWaveSlice

/-! Two entries in the same checkerboard block may differ in both
corner action and edge rotations. The finite offset table is an
external input to the transfer theorem. -/
namespace Fto.Lower.GlobalCheckerMixedOffsets

open FamilyWaveSlice

variable {G : Type} (g : Action G) (cost : G → Nat)

/-- An offset can leave a common gap precisely when it is the product
of a missed action and the inverse of another missed action. -/
theorem gap_iff (d : G) (r s : Nat) :
    (∃ x, r < cost x ∧ s < cost (g.mul d x)) ↔
    (∃ x y, r < cost x ∧ s < cost y ∧ d = g.mul y (g.inv x)) := by
  constructor
  · rintro ⟨x,hx,hy⟩
    exact ⟨x,g.mul d x,hx,hy,(g.undo d x).symm⟩
  · rintro ⟨x,y,hx,hy,hd⟩
    exact ⟨x,hx,by rw [hd,g.restore]; exact hy⟩

/-- A list containing every bad offset suffices for a whole-block
certificate whenever the actual offset is absent from the list. -/
theorem cover (bad : List G) (d : G) (r s : Nat)
    (complete : ∀ x y, r < cost x → s < cost y →
      g.mul y (g.inv x) ∈ bad)
    (safe : d ∉ bad) (x : G) :
    cost x ≤ r ∨ cost (g.mul d x) ≤ s := by
  by_cases hx : cost x ≤ r
  · exact Or.inl hx
  by_cases hy : cost (g.mul d x) ≤ s
  · exact Or.inr hy
  have h := complete x (g.mul d x) (by omega) (by omega)
  rw [g.undo] at h
  exact False.elim (safe h)

/-- Two translated miss sets can have empty joint intersection with
the original miss set even when each pair of balls leaves gaps. -/
theorem coverThree (d e : G) (r s t : Nat)
    (joint : ∀ x, r < cost x → s < cost (g.mul d x) →
      t < cost (g.mul e x) → False) (x : G) :
    cost x ≤ r ∨ cost (g.mul d x) ≤ s ∨ cost (g.mul e x) ≤ t := by
  by_cases hx : cost x ≤ r
  · exact Or.inl hx
  by_cases hy : cost (g.mul d x) ≤ s
  · exact Or.inr (Or.inl hy)
  by_cases hz : cost (g.mul e x) ≤ t
  · exact Or.inr (Or.inr hz)
  exact False.elim (joint x (by omega) (by omega) (by omega))

/-- Transport a certified pair of balls into actual puzzle positions.
The two entry scrambles and their budgets are supplied by the caller. -/
theorem finish (bad : List G) (d : G) (r s : Nat)
    (complete : ∀ x y, r < cost x → s < cost y →
      g.mul y (g.inv x) ∈ bad)
    (safe : d ∉ bad) (target : G → State)
    (left : ∀ x, cost x ≤ r → within (target x) 23)
    (right : ∀ x, cost (g.mul d x) ≤ s → within (target x) 23) :
    ∀ x, within (target x) 23 := by
  intro x
  rcases cover g cost bad d r s complete safe x with h | h
  · exact left x h
  · exact right x h

end Fto.Lower.GlobalCheckerMixedOffsets
