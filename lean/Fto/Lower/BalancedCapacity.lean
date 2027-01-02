import Fto.Lower.TailActionCapacity

/-! Balanced half-pair and opposite-face seam arithmetic. The physical
word and histogram linkage remains a separate native obligation. -/
namespace Fto.Lower.BalancedCapacity
open InvariantFactorCount TrailingCapacity EquivariantCapacity

theorem cross_le (a b : Nat) : a*b + a*b ≤ a*a + b*b := by
  rcases Nat.le_total a b with h | h
  · obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le h
    simp only [Nat.mul_add, Nat.add_mul, Nat.mul_comm k a]
    omega
  · obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le h
    simp only [Nat.mul_add, Nat.add_mul, Nat.mul_comm k b]
    omega

theorem pair_loss (a b : Nat) :
    3 * ((a+b)*(a+b)) ≤ 4 * (a*a+b*b+a*b) := by
  have h := cross_le a b
  simp only [Nat.add_mul, Nat.mul_add, Nat.mul_comm b a] at *
  omega

theorem four_sq (a b c d : Nat) :
    (a+b+c+d)*(a+b+c+d) ≤ 4*(a*a+b*b+c*c+d*d) := by
  have h₁ := cross_le a b
  have h₂ := cross_le a c
  have h₃ := cross_le a d
  have h₄ := cross_le b c
  have h₅ := cross_le b d
  have h₆ := cross_le c d
  simp only [Nat.add_mul, Nat.mul_add, Nat.mul_comm b a, Nat.mul_comm c a,
    Nat.mul_comm d a, Nat.mul_comm c b, Nat.mul_comm d b, Nat.mul_comm d c]
  omega

theorem seam_loss (a b c d e f g h : Nat) :
    3 * (((a+b)+(c+d)+(e+f)+(g+h)) * ((a+b)+(c+d)+(e+f)+(g+h))) ≤
    16 * (a*a+b*b+a*b + (c*c+d*d+c*d) + (e*e+f*f+e*f) + (g*g+h*h+g*h)) := by
  have p₁ := pair_loss a b
  have p₂ := pair_loss c d
  have p₃ := pair_loss e f
  have p₄ := pair_loss g h
  have q := four_sq (a+b) (c+d) (e+f) (g+h)
  omega

theorem seam_bound (n loss valid : Nat) (h₁ : 3*(n*n) ≤ 16*loss)
    (h₂ : valid+loss ≤ n*n) : 16*valid ≤ 13*(n*n) := by omega

def middle : List (Nat × Nat) := [(0,1),(2,13),(4,247),(5,192),(6,5460),
  (7,13632),(8,163020),(9,762528),(10,6316284),(11,40323648),
  (12,283665642),(13,2162588304),(14,14225095287),(15,120005068368),
  (16,773301881313)]

def cap (s : Nat) : Nat :=
  ((List.range (s+1)).map fun j =>
    (TailActionCapacity.tails[j]?.getD 0) *
      (countAt (23-j) weights middle corner +
       48 * countAt (23-j) edge center corner)).sum

theorem six : cap 6 = 379233650157866764528 := by decide +kernel
theorem deficit : cap 6 < 654336112126691174304 := by decide +kernel

#print axioms seam_bound
#print axioms seam_loss
#print axioms cross_le
#print axioms pair_loss
#print axioms six
#print axioms deficit
end Fto.Lower.BalancedCapacity
