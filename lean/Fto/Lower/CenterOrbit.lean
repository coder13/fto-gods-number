import Std

namespace Fto.Lower.CenterOrbit

/-- The right-action convention used by the centre-orbit index. -/
structure Laws (G X : Type) where
  mul : G → G → G
  inv : G → G
  one : G
  act : X → G → X
  assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  one_mul : ∀ a, mul one a = a
  mul_one : ∀ a, mul a one = a
  inv_mul : ∀ a, mul (inv a) a = one
  mul_inv : ∀ a, mul a (inv a) = one
  act_one : ∀ x, act x one = x
  act_mul : ∀ x a b, act (act x a) b = act x (mul a b)

variable {G X : Type} (L : Laws G X)

/-- Transport between two points in an orbit using its stabilizer.
The formula uses a transporter from the representative to each point. -/
theorem transport_iff (r : X) (a b g : G) :
    L.act (L.act r a) g = L.act r b ↔
      ∃ s, L.act r s = r ∧ g = L.mul (L.mul (L.inv a) s) b := by
  have cancelInv (x y : G) : L.mul (L.inv x) (L.mul x y) = y := by
    rw [← L.assoc, L.inv_mul, L.one_mul]
  have cancelRight (x y : G) : L.mul (L.mul x (L.inv y)) y = x := by
    rw [L.assoc, L.inv_mul, L.mul_one]
  have cancelLeft (x y : G) : L.mul x (L.mul (L.inv x) y) = y := by
    rw [← L.assoc, L.mul_inv, L.one_mul]
  constructor
  · intro h
    refine ⟨L.mul (L.mul a g) (L.inv b), ?_, ?_⟩
    · rw [← L.act_mul, ← L.act_mul, h, L.act_mul, L.mul_inv, L.act_one]
    · simp only [L.assoc, L.inv_mul, L.mul_one, cancelInv]
  · rintro ⟨s, hs, hg⟩
    rw [hg, L.act_mul, L.assoc, cancelLeft, ← L.act_mul, hs]

#print axioms transport_iff

end Fto.Lower.CenterOrbit
