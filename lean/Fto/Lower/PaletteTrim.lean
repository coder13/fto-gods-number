import Fto.Lower.GlobalCheckerCross
namespace Fto.Lower.PaletteTrim
open GlobalFrontierOverlap GlobalCheckerCells GlobalCheckerCross

/-- A pair disappears whenever either endpoint is discarded. -/
theorem pair (s a b i j lost : Nat) (ha : a*a ≤ s*s*i)
    (hb : b*b ≤ s*s*j) (hi : i ≤ lost) (hj : j ≤ lost) :
    a*b ≤ s*s*lost := by
  rcases Nat.le_total a b with h|h
  · exact Nat.le_trans (Nat.mul_le_mul_right b h)
      (Nat.le_trans hb (Nat.mul_le_mul_left _ hj))
  · exact Nat.le_trans (Nat.mul_le_mul_left a h)
      (Nat.le_trans ha (Nat.mul_le_mul_left _ hi))

/-- An integer upper bound on the cross term from Cauchy. -/
theorem isqrtCap (z a b k : Nat) (cs : z*z ≤ a*b)
    (cut : a*b < (k+1)*(k+1)) : z ≤ k := by
  by_cases h : z ≤ k
  · exact h
  have u : k+1 ≤ z := by omega
  exact False.elim ((Nat.not_lt_of_ge (Nat.le_trans (Nat.mul_le_mul u u) cs)) cut)

theorem saved (p q r : Nat)
    (hp : 578223230801 ≤ p) (hq : 571953757305 ≤ q) (hr : 522080150465 ≤ r) :
    2461284413654573055236 * 369600 * 100000000 ≤
    81 * 11520 * (5697834256 * p + 260746780465968 * q + 186446482464398052 * r) := by
  omega

theorem combinedTrim {X : Type} (book : Line → Occurrences X)
    (one both overlap hull moment : Nat)
    (counts : ∀ r ∈ netLines, matchesLine r (book r))
    (net : total netLines (fun r => paid (book r)) + hull ≤ 10*one)
    (entries : 2*one ≤ both+overlap)
    (mixed : 5*11520*overlap ≤ 11520*hull+4*moment)
    (energy : moment + 2461284413654573055236 ≤ 81*230130697894368270336) :
    115082914304110106968 ≤ both := by
  have cert : total netLines bound = 581032384755199582350 := by decide +kernel
  have h := priced netLines book _ counts (Nat.le_refl _)
  rw [cert] at h
  omega

#print axioms pair
#print axioms isqrtCap
#print axioms saved
#print axioms combinedTrim
end Fto.Lower.PaletteTrim
