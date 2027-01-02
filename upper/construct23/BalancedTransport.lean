import Fto.Model

/-! Weighted double counting for a balanced transport. Lists may contain
    repeats, so multiplicities are counted as supplied. -/
namespace Fto.Construct23.BalancedTransport

def total {α : Type} (xs : List α) (f : α → Nat) := (xs.map f).sum

private theorem total_cons {α : Type} (a : α) (xs : List α) (f : α → Nat) :
    total (a::xs) f = f a + total xs f := rfl

private theorem total_zero {α : Type} (xs : List α) : total xs (fun _ => 0) = 0 := by
  induction xs with
  | nil => rfl
  | cons a xs ih => rw [total_cons, ih]

private theorem total_add {α : Type} (xs : List α) (f g : α → Nat) :
    total xs (fun x => f x + g x) = total xs f + total xs g := by
  induction xs with
  | nil => rfl
  | cons a xs ih => rw [total_cons, total_cons, total_cons, ih]; omega

private theorem total_congr {α : Type} (xs : List α) {f g : α → Nat}
    (h : ∀ x ∈ xs, f x = g x) : total xs f = total xs g := by
  exact congrArg List.sum (List.map_congr_left h)

private theorem total_mono {α : Type} (xs : List α) {f g : α → Nat}
    (h : ∀ x ∈ xs, f x ≤ g x) : total xs f ≤ total xs g := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons a xs ih =>
    rw [total_cons, total_cons]
    exact Nat.add_le_add (h a (by simp)) (ih (fun x hx => h x (by simp [hx])))

private theorem swap {α β : Type} (xs : List α) (ys : List β) (f : α → β → Nat) :
    total xs (fun x => total ys (f x)) = total ys (fun y => total xs (fun x => f x y)) := by
  induction xs with
  | nil =>
    change 0 = total ys (fun _ => 0)
    induction ys with
    | nil => rfl
    | cons y ys ih => rw [total_cons, ← ih]
  | cons x xs ih =>
    rw [total_cons, ih]
    change total ys (f x) + total ys (fun y => total xs (fun z => f z y)) =
      total ys (fun y => f x y + total xs (fun z => f z y))
    exact (total_add _ _ _).symm

private theorem indicator {α : Type} (xs : List α) (p : α → Bool) (n : Nat) :
    total xs (fun x => if p x then n else 0) = n * xs.countP p := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    rw [total_cons, ih, List.countP_cons]
    cases p x <;> simp [Nat.mul_add, Nat.add_comm]

/-- Each source sends `row` units and each destination receives `col` units.
    If a good destination receives positive weight from a source, that
    source is certified. The resulting inequality counts multiplicities. -/
theorem count_bound {α β : Type} (xs : List α) (ys : List β)
    (weight : α → β → Nat) (cert : α → Bool) (good : β → Bool) (row col : Nat)
    (rows : ∀ x ∈ xs, total ys (weight x) = row)
    (cols : ∀ y ∈ ys, total xs (fun x => weight x y) = col)
    (support : ∀ x ∈ xs, ∀ y ∈ ys, 0 < weight x y → good y = true → cert x = true) :
    col * ys.countP good ≤ row * xs.countP cert := by
  let w := fun x y => if good y then weight x y else 0
  have low : total ys (fun y => total xs (fun x => w x y)) = col * ys.countP good := by
    rw [← indicator]
    apply total_congr
    intro y hy
    cases h : good y with
    | false => simpa only [w, h, Bool.false_eq_true, ↓reduceIte] using total_zero xs
    | true => simpa [w, h] using cols y hy
  have high : total xs (fun x => total ys (w x)) ≤ row * xs.countP cert := by
    rw [← indicator]
    apply total_mono
    intro x hx
    cases h : cert x with
    | true =>
      simp only [↓reduceIte]
      rw [← rows x hx]
      apply total_mono
      intro y hy
      dsimp [w]
      split <;> omega
    | false =>
      simp only [Bool.false_eq_true, ↓reduceIte]
      have zero : total ys (w x) = 0 := by
        calc
          _ = total ys (fun _ => 0) := by
            apply total_congr
            intro y hy
            dsimp [w]
            split
            · rename_i hg
              have hz : weight x y = 0 := by
                by_cases he : weight x y = 0
                · exact he
                · have bad := support x hx y hy (by omega) hg
                  simp [h] at bad
              exact hz
            · rfl
          _ = 0 := total_zero ys
      exact Nat.le_of_eq zero
  calc
    col * ys.countP good = total ys (fun y => total xs (fun x => w x y)) := low.symm
    _ = total xs (fun x => total ys (w x)) := (swap xs ys w).symm
    _ ≤ _ := high

/-- Uniform integer transport preserves the certified fraction. -/
theorem fraction {α β : Type} (xs : List α) (ys : List β)
    (w : α → β → Nat) (cert : α → Bool) (good : β → Bool) (row col : Nat)
    (rows : ∀ x ∈ xs, total ys (w x) = row)
    (cols : ∀ y ∈ ys, total xs (fun x => w x y) = col)
    (support : ∀ x ∈ xs, ∀ y ∈ ys, 0 < w x y → good y = true → cert x = true)
    (balance : row * xs.length = col * ys.length) (positive : 0 < row) :
    ys.countP good * xs.length ≤ xs.countP cert * ys.length := by
  have h := count_bound xs ys w cert good row col rows cols support
  have h' := Nat.mul_le_mul_right ys.length h
  have eq : col * ys.countP good * ys.length = row * (ys.countP good * xs.length) := by
    calc
      _ = (col * ys.length) * ys.countP good := by ac_rfl
      _ = (row * xs.length) * ys.countP good := by rw [balance]
      _ = row * (ys.countP good * xs.length) := by ac_rfl
  rw [eq] at h'
  -- Cancel the common positive factor.
  have h'' : row * (ys.countP good * xs.length) ≤ row * (xs.countP cert * ys.length) := by
    calc
      _ ≤ row * xs.countP cert * ys.length := h'
      _ = row * (xs.countP cert * ys.length) := by ac_rfl
  -- The normalized inequality uses the other balance equation.
  exact (Nat.le_of_mul_le_mul_left h'' positive)

/-- Physical specialization. A positive transport entry supplies an actual
    word of length at most two from the source to the destination. -/
theorem physical (xs ys : List Fto.State) (w : Fto.State → Fto.State → Nat)
    (good : Fto.State → Bool) (row col : Nat)
    (rows : ∀ x ∈ xs, total ys (w x) = row)
    (cols : ∀ y ∈ ys, total xs (fun x => w x y) = col)
    (balance : row * xs.length = col * ys.length) (positive : 0 < row)
    (paths : ∀ x ∈ xs, ∀ y ∈ ys, 0 < w x y →
      ∃ u : List Fto.Move, u.length ≤ 2 ∧ Fto.run x u = y)
    (solves : ∀ y ∈ ys, good y = true → Fto.within y 21) :
    letI := Classical.propDecidable
    ys.countP good * xs.length ≤ xs.countP (fun x => decide (Fto.within x 23)) * ys.length := by
  classical
  apply fraction xs ys w (fun x => decide (Fto.within x 23)) good row col rows cols _ balance positive
  intro x hx y hy hxy hg
  obtain ⟨u,hu,he⟩ := paths x hx y hy hxy
  have hy' := solves y hy hg
  rw [← he] at hy'
  exact decide_eq_true (Fto.prepend hy' (by omega))

private theorem total_perm {α : Type} {xs ys : List α} (p : xs.Perm ys) (f : α → Nat) :
    total xs f = total ys f := by
  induction p with
  | nil => rfl
  | cons a p ih => rw [total_cons, total_cons, ih]
  | swap a b l => simp only [total_cons]; omega
  | trans p q hp hq => exact hp.trans hq

/-- Lift a balanced transport on keys to a uniform bound on complete states.
    Each route permutes the full state inventory and maps its source fibre
    exactly onto its destination fibre. The route weight is independent of
    the other coordinates. -/
theorem fibres {α κ ρ : Type} [DecidableEq κ] (xs : List α) (rs : List ρ)
    (key : α → κ) (src dst : ρ → κ) (act : ρ → α → α) (units : ρ → Nat)
    (cert good : α → Bool) (row col : Nat)
    (perm : ∀ r ∈ rs, (xs.map (act r)).Perm xs)
    (keys : ∀ r ∈ rs, ∀ x ∈ xs, key x = src r ↔ key (act r x) = dst r)
    (outgoing : ∀ x ∈ xs, total rs (fun r => if key x = src r then units r else 0) = row)
    (incoming : ∀ x ∈ xs, good x = true →
      total rs (fun r => if key x = dst r then units r else 0) = col)
    (sound : ∀ x ∈ xs, ∀ r ∈ rs, key x = src r → good (act r x) = true → cert x = true) :
    col * xs.countP good ≤ row * xs.countP cert := by
  let f := fun x r => if key x = src r ∧ good (act r x) = true then units r else 0
  let g := fun y r => if key y = dst r ∧ good y = true then units r else 0
  have reindex : ∀ r ∈ rs, total xs (fun x => f x r) = total xs (fun y => g y r) := by
    intro r hr
    calc
      _ = total xs (fun x => g (act r x) r) := by
        apply total_congr
        intro x hx
        simp only [f, g, keys r hr x hx]
      _ = total (xs.map (act r)) (fun y => g y r) := by
        simp only [total, List.map_map, Function.comp_def]
      _ = _ := total_perm (perm r hr) _
  have low : total xs (fun x => total rs (f x)) = col * xs.countP good := by
    calc
      _ = total rs (fun r => total xs (fun x => f x r)) := swap _ _ _
      _ = total rs (fun r => total xs (fun y => g y r)) := total_congr _ reindex
      _ = total xs (fun y => total rs (g y)) := (swap _ _ _).symm
      _ = total xs (fun y => if good y then col else 0) := by
        apply total_congr
        intro y hy
        cases h : good y with
        | false => simpa only [g, h, Bool.false_eq_true, and_false, ↓reduceIte] using total_zero rs
        | true => simpa [g, h] using incoming y hy h
      _ = _ := indicator _ _ _
  have high : total xs (fun x => total rs (f x)) ≤ row * xs.countP cert := by
    rw [← indicator]
    apply total_mono
    intro x hx
    cases h : cert x with
    | true =>
      simp only [↓reduceIte]
      rw [← outgoing x hx]
      apply total_mono
      intro r hr
      by_cases h₁ : key x = src r <;> by_cases h₂ : good (act r x) = true <;>
        simp [f, h₁, h₂]
    | false =>
      simp only [Bool.false_eq_true, ↓reduceIte]
      apply Nat.le_of_eq
      calc
        _ = total rs (fun _ => 0) := by
          apply total_congr
          intro r hr
          dsimp [f]
          split
          · rename_i hh
            have bad := sound x hx r hr hh.1 hh.2
            simp [h] at bad
          · rfl
        _ = _ := total_zero _
  rw [← low]
  exact high

#print axioms count_bound
#print axioms fraction
#print axioms physical
#print axioms fibres
end Fto.Construct23.BalancedTransport
