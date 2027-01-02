import Fto.Model

/-! Charged guard lifting. The guard is a predicate of the *full* state.
    The finite center-distance census and a uniform solution bound for the
    guard are separate obligations. -/
namespace Fto.Lower.GuardTransfer
open Fto

def near (guard : State → Prop) (d : Nat) (s : State) : Prop :=
  ∃ u : List Move, u.length ≤ d ∧ guard (run s u)

theorem lift {guard : State → Prop} {s : State} {d n : Nat}
    (legal_s : legal s)
    (supply : ∀ t, legal t → guard t → within t n)
    (entry : near guard d s) : within s (d+n) := by
  obtain ⟨u,hu,hg⟩ := entry
  have h := supply (run s u) (legal_run legal_s u) hg
  exact prepend h (by omega)

/-- If the full guard is solved in 21, only the states outside its
    two-turn neighbourhood can remain unresolved at 23. -/
theorem residual {guard : State → Prop} {s : State}
    (legal_s : legal s)
    (supply : ∀ t, legal t → guard t → within t 21)
    (hard : ¬ within s 23) : ¬ near guard 2 s := by
  intro h
  exact hard (lift legal_s supply h)

/-- The corresponding one-turn transfer with a 22-turn supply. -/
theorem residualOne {guard : State → Prop} {s : State}
    (legal_s : legal s)
    (supply : ∀ t, legal t → guard t → within t 22)
    (hard : ¬ within s 23) : ¬ near guard 1 s := by
  intro h
  exact hard (lift legal_s supply h)

#print axioms lift
#print axioms residual
#print axioms residualOne
end Fto.Lower.GuardTransfer
