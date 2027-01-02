import Lean

/-! Integer multiplicity bounds for costed coverage. The weights can be
    physical orbit sizes, provided the enumerated representatives are distinct. -/
namespace Fto.Construct23.WeightedMultiplicity

-- At a representative, each Boolean records whether one priced offer
-- covers it. The recurrence counts unordered pairs of covering offers.
def hits : List Bool → Nat
  | [] => 0
  | b :: bs => hits bs + (if b then 1 else 0)

def pairs : List Bool → Nat
  | [] => 0
  | b :: bs => pairs bs + (if b then hits bs else 0)

theorem pairs_formula (bs : List Bool) : 2 * pairs bs = hits bs * (hits bs - 1) := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    cases b with
    | false => simpa [pairs, hits] using ih
    | true =>
      change 2 * (pairs bs + hits bs) = (hits bs + 1) * ((hits bs + 1) - 1)
      cases h : hits bs with
      | zero => simp [h] at ih ⊢; omega
      | succ n =>
        rw [h] at ih
        simp only [Nat.add_sub_cancel] at *
        simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul] at *
        omega

def offered {α : Type} (ps : List (α → Bool)) (x : α) := hits (ps.map fun p => p x)

def intersections {α : Type} (ps : List (α → Bool)) (x : α) := pairs (ps.map fun p => p x)

theorem pair_weight {α : Type} (ps : List (α → Bool)) (x : α) :
    2 * intersections ps x = offered ps x * (offered ps x - 1) :=
  pairs_formula _

def gross {α : Type} (xs : List α) (w d : α → Nat) : Nat :=
  (xs.map fun x => w x * d x).sum

def doubledPairs {α : Type} (xs : List α) (w d : α → Nat) : Nat :=
  (xs.map fun x => w x * (d x * (d x - 1))).sum

def covered {α : Type} (xs : List α) (w d : α → Nat) : Nat :=
  (xs.map fun x => if d x = 0 then 0 else w x).sum

def pairMass {α : Type} (xs : List α) (w : α → Nat)
    (ps : List (α → Bool)) := (xs.map fun x => w x * intersections ps x).sum

theorem pairMass_eq {α : Type} (xs : List α) (w : α → Nat) (ps : List (α → Bool)) :
    2 * pairMass xs w ps = doubledPairs xs w (offered ps) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    have h := pair_weight ps x
    have h' : 2 * (w x * intersections ps x) =
        w x * (offered ps x * (offered ps x - 1)) := by
      rw [← h]
      simp only [Nat.mul_left_comm]
    simp only [pairMass, doubledPairs, List.map_cons, List.sum_cons, Nat.mul_add] at *
    omega

-- The consecutive integer factors have nonnegative product.
theorem point (k d : Nat) (hd : d ≠ 0) :
    2 * k * d ≤ d * (d - 1) + k * (k + 1) := by
  obtain ⟨z, hz⟩ : ∃ z, d = z+1 := ⟨d-1, by omega⟩
  subst d
  have twice (a b : Nat) : 2*a*b = a*b+a*b := by
    rw [Nat.two_mul, Nat.add_mul]
  rw [twice]
  by_cases hk : k ≤ z
  · obtain ⟨x, hx⟩ : ∃ x, z = k+x := ⟨z-k, by omega⟩
    subst z
    simp only [Nat.add_sub_cancel, Nat.mul_add, Nat.add_mul, Nat.mul_one,
      Nat.one_mul]
    simp only [Nat.mul_comm x k]
    omega
  · obtain ⟨x, hx⟩ : ∃ x, k = (z+1)+x := ⟨k-(z+1), by omega⟩
    subst k
    simp only [Nat.add_sub_cancel, Nat.mul_add, Nat.add_mul, Nat.mul_one,
      Nat.one_mul]
    simp only [Nat.mul_comm x z]
    omega

theorem weighted_point (k w d : Nat) :
    2 * k * (w * d) ≤ w * (d * (d - 1)) + k * (k+1) * (if d = 0 then 0 else w) := by
  by_cases hd : d = 0
  · simp [hd]
  · simp only [hd, ↓reduceIte]
    have h := Nat.mul_le_mul_left w (point k d hd)
    simpa only [Nat.mul_add, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm] using h

theorem bound {α : Type} (xs : List α) (w d : α → Nat) (k : Nat) :
    2 * k * gross xs w d ≤ doubledPairs xs w d + k * (k+1) * covered xs w d := by
  induction xs with
  | nil => simp [gross, doubledPairs, covered]
  | cons x xs ih =>
    have hp := weighted_point k (w x) (d x)
    simp only [gross, doubledPairs, covered, List.map_cons, List.sum_cons] at *
    simp only [Nat.mul_add] at *
    omega

-- Supply an upper bound on doubled pair intersections. This form avoids
-- subtraction and rounding in the kernel-checkable certificate.
theorem certificate {α : Type} (xs : List α) (w d : α → Nat)
    (k g p u : Nat) (hg : g ≤ gross xs w d) (hp : doubledPairs xs w d ≤ p)
    (hu : covered xs w d ≤ u) :
    2 * k * g ≤ p + k * (k+1) * u := by
  have h := bound xs w d k
  have h₁ := Nat.mul_le_mul_left (2*k) hg
  have h₂ := Nat.mul_le_mul_left (k*(k+1)) hu
  omega

theorem offer_certificate {α : Type} (xs : List α) (w : α → Nat)
    (ps : List (α → Bool)) (k g p u : Nat)
    (hg : g ≤ gross xs w (offered ps)) (hp : pairMass xs w ps ≤ p)
    (hu : covered xs w (offered ps) ≤ u) :
    2 * k * g ≤ 2*p + k*(k+1)*u := by
  apply certificate xs w (offered ps) k g (2*p) u hg _ hu
  rw [← pairMass_eq]
  exact Nat.mul_le_mul_left 2 hp

#print axioms pairMass_eq
#print axioms offer_certificate
#print axioms bound
#print axioms certificate
end Fto.Construct23.WeightedMultiplicity
