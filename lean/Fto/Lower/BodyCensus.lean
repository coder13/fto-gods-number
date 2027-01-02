import Fto.Lower.Batch

namespace Fto.Lower.BodyCensus

/-- Arithmetic for the census formula. The correspondence between legal
states and the factors is established by the separate reachability argument. -/
def censusFactorial : Nat → Nat
  | 0 => 1
  | n+1 => (n+1) * censusFactorial n

def bodyPopulation : Nat :=
  (censusFactorial 12 / 2) * (censusFactorial 12 / (censusFactorial 3)^4)^2

theorem bodyPopulation_value : bodyPopulation = 32716805603328000000 := by
  decide +kernel

theorem positionPopulation_value :
    bodyPopulation * 11520 / 12 = 31408133379194880000000 := by
  decide +kernel

/-- A certificate can prove coverage using one transition per body and
move. The predicate K describes the admissible corner rows separately. -/
theorem upper_of_product {B K : State → Prop} {n : Nat}
    (rootB : B (body solved)) (rootK : K (corners solved))
    (nextB : ∀ b, B b → ∀ m, B (step b m))
    (nextK : ∀ k, K k → ∀ m, K (step k m))
    (hits : ∀ b, B b → ∀ k, K k → covered b n k) : upper n := by
  have closed {P : State → Prop} (next : ∀ x, P x → ∀ m, P (step x m))
      (w : List Move) (x : State) (hx : P x) : P (run x w) := by
    induction w generalizing x with
    | nil => exact hx
    | cons m w ih => exact ih _ (next x hx m)
  intro s hs
  obtain ⟨w,rfl⟩ := hs
  apply (batch_iff rfl n).mpr
  rw [body_run, corners_run]
  exact hits _ (closed nextB w _ rootB) _ (closed nextK w _ rootK)

#print axioms bodyPopulation_value
#print axioms positionPopulation_value
#print axioms upper_of_product
end Fto.Lower.BodyCensus
