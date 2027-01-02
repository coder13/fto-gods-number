import Std

/-! A fixed list of exits used unchanged on every physical orientation.
The two input inequalities are upper charges on individual exits summed
over 48 pullbacks, and necessary residual coverage for every pullback.
The physical tables and their transport are separate native obligations. -/
namespace Fto.Lower.ExitMenu

def total {α β : Type} (xs : List α) (ys : List β) (f : α → β → Nat) :=
  (xs.map fun x => (ys.map (f x)).sum).sum

theorem split {α : Type} (xs : List α) (f g : α → Nat) :
    (xs.map fun x => f x + g x).sum = (xs.map f).sum + (xs.map g).sum := by
  induction xs with
  | nil => simp
  | cons a xs ih => simp only [List.map_cons, List.sum_cons, ih]; omega

theorem transpose {α β : Type} (xs : List α) (ys : List β) (f : α → β → Nat) :
    total xs ys f = total ys xs (fun y x => f x y) := by
  induction xs with
  | nil =>
    simp [total]
    induction ys with
    | nil => rfl
    | cons y ys ih => simp [← ih]
  | cons a xs ih =>
    unfold total at *
    simp only [List.map_cons, List.sum_cons, ih]
    exact (split ys (f a) (fun y => (xs.map fun x => f x y).sum)).symm

theorem lower {α : Type} (xs : List α) (f : α → Nat) (n : Nat)
    (h : ∀ x ∈ xs, n ≤ f x) : xs.length * n ≤ (xs.map f).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.mem_cons, forall_eq_or_imp] at h
    simp only [List.length_cons, Nat.add_mul, Nat.one_mul, List.map_cons, List.sum_cons]
    have := ih h.2
    omega

def base : Nat := 1311206637704082 - 2062102474962 - 15608338000966
def demand : Nat := 1573679923200000
def price (switched : Bool) : Nat :=
  if switched then 266706680418912 else 279403755162084

theorem menu {G E : Type} (gs : List G) (es : List E)
    (f : G → E → Nat) (s : E → Bool)
    (size : gs.length = 48)
    (cover : ∀ g ∈ gs, demand ≤ base + (es.map (f g)).sum)
    (budget : ∀ e ∈ es, (gs.map fun g => f g e).sum ≤ price (s e)) :
    49 ≤ es.length ∧ (es.length = 49 → (es.filter s).length ≤ 19) := by
  have lo : 48 * 280143725971846 ≤ total gs es f := by
    rw [← size]
    apply lower
    intro g hg
    have := cover g hg
    unfold demand base at this
    omega
  rw [transpose] at lo
  have hi : total es gs (fun e g => f g e) +
      (es.filter s).length * 12697074743172 ≤ es.length * 279403755162084 := by
    clear lo cover
    induction es with
    | nil => simp [total]
    | cons e es ih =>
      have h := budget e (by simp)
      have tail := ih (fun x hx => budget x (by simp [hx]))
      unfold total at *
      cases eq : s e <;> simp [price, eq, Nat.add_mul] at h tail ⊢ <;> omega
  omega

#print axioms menu
end Fto.Lower.ExitMenu
