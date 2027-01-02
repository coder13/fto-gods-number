import Fto.Lower.GlobalCheckerCross

/-! Algebraic justification for counting fibres of a fixed-middle product.
No assertion about the number of legal FTO states is made here. -/
namespace Fto.Lower.CheckerTripleFibres
open GlobalCheckerCross

section
variable {X : Type} (g : Group X)
local infixl:70 " ⬝ " => g.mul
local prefix:80 "~ " => g.inv

private theorem reverseUndo (x y : X) : x ⬝ ~y ⬝ y = x := by
  simpa only [g.twice] using g.undo x (~y)

/-- Equal products give an element in both copies of the outer subgroup. -/
theorem collision (A : X → Prop)
    (am : ∀ x y, A x → A y → A (x ⬝ y))
    (ai : ∀ x, A x → A (~x))
    {a a' b c c' : X} (ha : A a) (ha' : A a')
    (hc : A c) (hc' : A c')
    (eq : a ⬝ b ⬝ c = a' ⬝ b ⬝ c') :
    A (~a' ⬝ a) ∧ A (~b ⬝ (~a' ⬝ a) ⬝ b) := by
  have bridge : ~a' ⬝ a = b ⬝ c' ⬝ ~c ⬝ ~b := by
    calc
      ~a' ⬝ a = (~a' ⬝ (a ⬝ b ⬝ c)) ⬝ ~c ⬝ ~b := by
        calc
          ~a' ⬝ a = ((~a' ⬝ a ⬝ b) ⬝ c) ⬝ ~c ⬝ ~b := by rw [g.undo,g.undo]
          _ = (~a' ⬝ (a ⬝ b ⬝ c)) ⬝ ~c ⬝ ~b := by simp only [g.assoc]
      _ = (~a' ⬝ (a' ⬝ b ⬝ c')) ⬝ ~c ⬝ ~b := by rw [eq]
      _ = b ⬝ c' ⬝ ~c ⬝ ~b := by
        simp only [g.assoc,g.cancel']
  refine ⟨am _ _ (ai _ ha') ha, ?_⟩
  rw [bridge]
  have simpl : ~b ⬝ (b ⬝ c' ⬝ ~c ⬝ ~b) ⬝ b = c' ⬝ ~c := by
    calc
      _ = ((~b ⬝ (b ⬝ (c' ⬝ ~c))) ⬝ ~b) ⬝ b := by simp only [g.assoc]
      _ = (c' ⬝ ~c) ⬝ ~b ⬝ b := by rw [g.cancel']
      _ = c' ⬝ ~c := reverseUndo g _ _
  rw [simpl]
  exact am _ _ hc' (ai _ hc)

/-- A trivial conjugate intersection makes the fixed-middle map injective.
This criterion applies also after restricting the outer factors by cost. -/
theorem injective (A : X → Prop)
    (am : ∀ x y, A x → A y → A (x ⬝ y))
    (ai : ∀ x, A x → A (~x))
    {b : X} (separate : ∀ x, A x → A (~b ⬝ x ⬝ b) →
      ∀ y, x = ~y ⬝ y)
    {a a' c c' : X} (ha : A a) (ha' : A a')
    (hc : A c) (hc' : A c')
    (eq : a ⬝ b ⬝ c = a' ⬝ b ⬝ c') : a = a' ∧ c = c' := by
  obtain ⟨h,k⟩ := collision g A am ai ha ha' hc hc' eq
  have same : ~a' ⬝ a = ~a' ⬝ a' := separate _ h k a'
  have aa : a = a' := by
    have e := congrArg (g.mul a') same
    simpa only [g.cancel] using e
  subst a'
  have e : ~ (a ⬝ b) ⬝ ((a ⬝ b) ⬝ c) = ~ (a ⬝ b) ⬝ ((a ⬝ b) ⬝ c') :=
    congrArg (g.mul (~(a ⬝ b))) eq
  exact ⟨rfl, by simpa only [g.cancel'] using e⟩

end
#print axioms collision
#print axioms injective
end Fto.Lower.CheckerTripleFibres
