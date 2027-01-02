import Std

/-! Unique factorization across two subgroups with trivial intersection. -/
namespace Fto.Lower.CheckerPairInjective

theorem pair_injective {G : Type} (mul : G → G → G) (inv : G → G) (one : G)
    (assoc : ∀ x y z, mul (mul x y) z = mul x (mul y z))
    (li : ∀ x, mul (inv x) x = one)
    (ri : ∀ x, mul x (inv x) = one)
    (lm : ∀ x, mul one x = x) (rm : ∀ x, mul x one = x)
    (cancel : ∀ x y z, mul x y = mul x z → y = z)
    (A B : G → Prop)
    (ai : ∀ x, A x → A (inv x)) (am : ∀ x y, A x → A y → A (mul x y))
    (bi : ∀ x, B x → B (inv x)) (bm : ∀ x y, B x → B y → B (mul x y))
    (trivial : ∀ x, A x → B x → x = one)
    {a a' b b' : G} (ha : A a) (ha' : A a') (hb : B b) (hb' : B b')
    (eq : mul a b = mul a' b') : a = a' ∧ b = b' := by
  have bridge : mul (inv a') a = mul b' (inv b) := by
    calc
      mul (inv a') a = mul (mul (inv a') (mul a b)) (inv b) := by
        rw [← assoc (inv a') a b, assoc (mul (inv a') a) b (inv b), ri, rm]
      _ = mul b' (inv b) := by
        rw [eq, ← assoc (inv a') a' b', li, lm]
  have t : mul (inv a') a = one :=
    trivial _ (am _ _ (ai _ ha') ha) (bridge ▸ bm _ _ hb' (bi _ hb))
  have aa : a = a' := cancel (inv a') a a' (t.trans (li a').symm)
  subst a'
  exact ⟨rfl, cancel _ _ _ eq⟩

end Fto.Lower.CheckerPairInjective
