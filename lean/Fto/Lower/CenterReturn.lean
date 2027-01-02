import Fto.Model

/-! Matching half routes is necessary for a centre-solved endpoint.
The concrete route counts and group-order computations are checked separately.
-/
namespace Fto.Lower.CenterReturn

/-- In a reversible projection, a route followed by the inverse of a
second route reaches the target exactly when their projections meet. -/
theorem matching_halves {S M : Type}
    (act : S → List M → S) (rev : List M → List M)
    (append : ∀ s u v, act s (u ++ v) = act (act s u) v)
    (cancel : ∀ s w, act (act s (rev w)) w = s)
    (cancel' : ∀ s w, act (act s w) (rev w) = s)
    (start target : S) (u v : List M) :
    act start (u ++ rev v) = target ↔ act start u = act target v := by
  rw [append]
  constructor
  · intro h
    have hh := congrArg (fun s => act s v) h
    simpa only [cancel] using hh
  · intro h
    rw [h, cancel']

/-- A route-pair inventory smaller than the number of distinct targets
cannot cover every target if each pair determines at most one target.
The finite counting premise is supplied by the concrete inventory. -/
theorem insufficient_inventory (pairs targets : Nat)
    (strict : pairs < targets) : ¬ targets ≤ pairs := by omega

/-- A fixed sum of uniform phase bounds cannot yield 23 when each
phase requires at least 12 in its own worst case. -/
theorem no_uniform_23 (first second : Nat)
    (a : 12 ≤ first) (b : 12 ≤ second) : ¬ first + second ≤ 23 := by omega

theorem no_uniform_24 (first second : Nat)
    (a : 12 ≤ first) (b : 13 ≤ second) : ¬ first + second ≤ 24 := by omega

#print axioms matching_halves
#print axioms no_uniform_23
end Fto.Lower.CenterReturn
