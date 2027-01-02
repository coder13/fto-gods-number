import Std

/-! An intersection bound from counts of completions per named body.
Use oriented templates as rows, 576 names as columns, and at most
11,520 corners in each cell. Counts are numerical inputs. -/
namespace Fto.Lower.GlobalFrontierOverlap

def total {α : Type} (xs : List α) (f : α → Nat) := (xs.map f).sum
def above {α : Type} (xs : List α) (f : α → Nat) (k : Nat) :=
  total xs (fun x => if k < f x then 1 else 0)

def levels : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n+1, f => levels n f + f n

theorem mono {α : Type} {f g : α → Nat} (xs : List α)
    (h : ∀ x, f x ≤ g x) : total xs f ≤ total xs g := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih => exact Nat.add_le_add (h x) ih

theorem up {α : Type} {f g : α → Nat} (xs : List α)
    (h : ∀ x, f x ≤ g x) (k : Nat) : above xs f k ≤ above xs g k := by
  apply mono
  intro x
  have := h x
  split <;> split <;> omega

theorem countBound {α : Type} (xs : List α) (f : α → Nat) (k : Nat) :
    above xs f k ≤ xs.length := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    change (if k < f x then 1 else 0) + above xs f k ≤ xs.length + 1
    split <;> omega

private theorem sum_levels {α : Type} (xs : List α) (f : α → Nat → Nat) (n : Nat) :
    total xs (fun x => levels n (f x)) =
      levels n (fun k => total xs (fun x => f x k)) := by
  induction n with
  | zero =>
    induction xs with
    | nil => rfl
    | cons x xs h =>
      change 0 + total xs (fun a => levels 0 (f a)) = 0
      rw [h]; rfl
  | succ n ih =>
    rw [levels,← ih]
    clear ih
    induction xs with
    | nil => simp [total]
    | cons x xs ht =>
      simp only [total,List.map_cons,List.sum_cons,levels] at *
      omega

theorem layer_cake {α : Type} (xs : List α) (f : α → Nat) (n : Nat)
    (h : ∀ x, f x ≤ n) : total xs f = levels n (above xs f) := by
  have one (z : Nat) : levels n (fun k => if k < z then 1 else 0) = min z n := by
    clear h
    induction n with
    | zero => simp [levels]
    | succ n ih => rw [levels,ih]; split <;> omega
  have id : f = fun x => levels n (fun k => if k < f x then 1 else 0) := by
    funext x
    exact ((one _).trans (Nat.min_eq_left (h x))).symm
  exact (congrArg (total xs) id).trans
    (sum_levels xs (fun x k => if k < f x then 1 else 0) n)

theorem level_mono {f g : Nat → Nat} (n : Nat) (le : ∀ i, f i ≤ g i) :
    levels n f ≤ levels n g := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih => exact Nat.add_le_add ih (le n)

variable {α β : Type} (rows : List α) (names : List β)
def count (a : α → β → Nat) := total rows (fun x => total names (a x))
def height (a : α → β → Nat) (k j : Nat) :=
  above rows (fun x => above names (a x) k) j

theorem decompose (a : α → β → Nat) (n : Nat) (h : ∀ x y, a x y ≤ n) :
    count rows names a =
    levels n (fun k => levels names.length (height rows names a k)) := by
  unfold count
  have e (x : α) := layer_cake names (a x) n (h x)
  simp only [e]
  rw [sum_levels rows (fun x => above names (a x))]
  apply congrArg (levels n)
  funext k
  exact layer_cake rows (fun x => above names (a x) k) names.length
    (fun x => countBound names (a x) k)

/-- For each pair of thresholds the common profiles can occupy at
most the smaller number of cells. No independence is assumed. -/
theorem intersection {a b c : α → β → Nat} (n : Nat)
    (bounded : ∀ x y, c x y ≤ n)
    (left : ∀ x y, c x y ≤ a x y) (right : ∀ x y, c x y ≤ b x y) :
    count rows names c ≤ levels n (fun k => levels names.length
      (fun j => min (height rows names a k j) (height rows names b k j))) := by
  rw [decompose rows names c n bounded]
  apply level_mono
  intro k
  apply level_mono
  intro j
  exact Nat.le_min.mpr ⟨up rows (fun x => up names (left x) k) j,
    up rows (fun x => up names (right x) k) j⟩

#print axioms intersection
end Fto.Lower.GlobalFrontierOverlap
