import Fto.Model

namespace Fto.Lower.PaletteRadius

def fixed (i : Site) : Bool :=
  (24 ≤ i.val && i.val < 36) || (45 ≤ i.val && i.val < 51) || 54 ≤ i.val

def same (s t : State) := ∀ i, fixed i = true → s i = t i

theorem stable : ∀ (m : Move) (i : Site), fixed i = true → fixed (src m i) = true := by
  decide +kernel

theorem transfer {s t : State} (h : same s t) (u : List Move) :
    same (run s u) (run t u) := by
  induction u generalizing s t with
  | nil => exact h
  | cons m u ih =>
    exact ih (s := step s m) (t := step t m) fun i hi => h _ (stable m i hi)

def back : List Move → List Move
  | [] => []
  | m :: u => back u ++ [inverse m]

theorem undo (s : State) (u : List Move) : run (run s u) (back u) = s := by
  induction u generalizing s with
  | nil => rfl
  | cons m u ih =>
    change run (run (step s m) u) (back u ++ [inverse m]) = s
    rw [run_append, ih]
    exact undo_step s m

theorem cost (u : List Move) : (back u).length = u.length := by
  induction u with
  | nil => rfl
  | cons m u ih => simp [back, ih]

theorem spread {s t : State} {n : Nat} (u : List Move)
    (cover : ∀ x, legal x → same x s → within x n)
    (budget : u.length + n ≤ 23) (ht : legal t) (eq : same t (run s u)) :
    within t 23 := by
  have h := transfer eq (back u)
  rw [undo] at h
  exact prepend (cover _ (legal_run ht _) h) (by rw [cost]; exact budget)

#print axioms spread
end Fto.Lower.PaletteRadius

namespace Fto.Lower.PaletteRadius

def fill (s a : State) : State := fun i => if fixed i then s i else a i

theorem fill_same (s a : State) : same (fill s a) s := by
  intro i hi
  simp [fill, hi]

/-- Conditional obstruction. Native tests supply two candidate lists,
    whose completeness and the product legality are separate obligations. -/
theorem disjoint_probes {a b : State} {n : Nat} {P Q : State → Prop}
    (left : ∀ x, within (fill x a) n → P x)
    (right : ∀ x, within (fill x b) n → Q x)
    (empty : ∀ x, P x → Q x → False)
    (s : State) (ha : legal (fill s a)) (hb : legal (fill s b)) :
    ¬ (∀ x, legal x → same x s → within x n) := by
  intro all
  exact empty s (left s (all _ ha (fill_same s a))) (right s (all _ hb (fill_same s b)))

#print axioms disjoint_probes
end Fto.Lower.PaletteRadius
