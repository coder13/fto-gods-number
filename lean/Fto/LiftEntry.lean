import Fto.Model

namespace Fto.LiftEntry

/- Common descents on the physical graph. An edge lift is retained
exactly when it can reach a particular subset of the short targets
within the ordinary entrance distance. No restriction on the other
centres or the corners enters this statement. -/

structure Census where
  ordinary : State → Nat
  short : State → Nat
  target : State → Prop
  marked : State → Prop
  nested : ∀ x, legal x → ordinary x ≤ short x
  goalRank : ∀ x, legal x → target x → short x = 0
  ordinaryStep : ∀ x, legal x → ∀ m, ordinary x ≤ ordinary (step x m) + 1
  shortStep : ∀ x, legal x → ∀ m, short x ≤ short (step x m) + 1
  seeds : ∀ x, legal x → ordinary x = 0 → (marked x ↔ target x)
  recur : ∀ x, legal x → 0 < ordinary x → ordinary x ≤ 9 →
    (marked x ↔ ordinary x = short x ∧
      ∃ m, ordinary (step x m) + 1 = ordinary x ∧ short (step x m) + 1 = short x ∧
        marked (step x m))

variable (c : Census)

theorem lower (x : State) (hx : legal x) (w : List Move)
    (hit : c.target (run x w)) : c.short x ≤ w.length := by
  induction w generalizing x with
  | nil => exact Nat.le_of_eq (c.goalRank x hx hit)
  | cons m w ih =>
    have hm : legal (step x m) := legal_run hx [m]
    have a := ih _ hm hit
    have b := c.shortStep x hx m
    rw [List.length_cons]
    omega

theorem exactEntry (x : State) (hx : legal x) (bound : c.ordinary x ≤ 9) :
    c.marked x ↔ ∃ w : List Move, w.length ≤ c.ordinary x ∧ c.target (run x w) := by
  by_cases z : c.ordinary x = 0
  · rw [c.seeds x hx z, z]
    constructor
    · exact fun h => ⟨[],Nat.le_refl _,h⟩
    · rintro ⟨_ | ⟨m,w⟩,len,hit⟩
      · exact hit
      · simp at len
  rw [c.recur x hx (by omega) bound]
  constructor
  · rintro ⟨_,m,down,_,ok⟩
    have hm : legal (step x m) := legal_run hx [m]
    obtain ⟨u,len,hit⟩ := (exactEntry (step x m) hm (by omega)).mp ok
    exact ⟨m::u, by rw [List.length_cons]; omega,hit⟩
  · rintro ⟨u,len,hit⟩
    have a := c.nested x hx
    have b := lower c x hx u hit
    refine ⟨by omega,?_⟩
    cases u with
    | nil => simp at b; omega
    | cons m w =>
      have hm : legal (step x m) := legal_run hx [m]
      have e := c.ordinaryStep x hx m
      have f := c.shortStep x hx m
      have g := c.nested (step x m) hm
      have h := lower c (step x m) hm w hit
      have drop : c.ordinary (step x m) + 1 = c.ordinary x := by
        rw [List.length_cons] at len
        omega
      rw [List.length_cons] at len
      refine ⟨m,drop,by omega,?_⟩
      exact (exactEntry (step x m) hm (by omega)).mpr ⟨w,by omega,hit⟩
termination_by c.ordinary x
decreasing_by all_goals omega

theorem finish (endgame : ∀ y, legal y → c.target y → within y 22)
    {x : State} (hx : legal x) (bound : c.ordinary x ≤ 9) (ok : c.marked x) :
    within x (c.ordinary x + 22) := by
  obtain ⟨u,len,hit⟩ := (exactEntry c x hx bound).mp ok
  exact prepend (endgame _ (legal_run hx u) hit) (by omega)

end Fto.LiftEntry

#print axioms Fto.LiftEntry.exactEntry
#print axioms Fto.LiftEntry.finish
