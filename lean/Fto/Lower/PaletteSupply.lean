namespace Fto.Lower.PaletteSupply

/-- Each row holds supply per prefix and the count of chosen prefixes
arriving at this source. The cap is the total number of distinct prefixes. -/
theorem threshold (xs : List (Nat × Nat)) (k cap : Nat)
    (limit : ∀ x ∈ xs, x.2 ≤ cap) :
    (xs.map fun x => x.1 * x.2).sum ≤
    k * (xs.map Prod.snd).sum + cap * (xs.map fun x => x.1 - k).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have a := ih (fun y hy => limit y (by simp [hy]))
    have b := Nat.mul_le_mul_right x.2 (show x.1 ≤ k + (x.1 - k) by omega)
    have c := Nat.mul_le_mul_left (x.1 - k) (limit x (by simp))
    rw [Nat.add_mul, Nat.mul_comm (x.1-k)] at b
    rw [Nat.mul_comm (x.1-k), Nat.mul_comm (x.1-k) cap] at c
    simp only [List.map_cons,List.sum_cons,Nat.mul_add]
    omega

theorem instances (xs : List (Nat × Nat))
    (limit : ∀ x ∈ xs, x.2 ≤ 175861648161)
    (covered : 239500800 * 369600 * 369600 * 11520 ≤ (xs.map fun x => x.1*x.2).sum)
    (supply : (xs.map fun x => x.1 - 448179751).sum ≤ 848633851512) :
    507955685704821 ≤ (xs.map Prod.snd).sum := by
  have := threshold xs 448179751 175861648161 limit
  omega

theorem uniform (n : Nat) (cover : 239500800 * 369600 * 369600 * 11520 ≤
    n * (12 * 380001797278497)) : 82652592 ≤ n := by omega

theorem local_bounds (n : Nat) :
    (369600 * 11520 ≤ n * 1651007929 → 3 ≤ n) ∧
    (369600 * 369600 * 11520 ≤ n * 1651007929 → 953164 ≤ n) ∧
    (369600 * 11520 ≤ n * 808639373 → 6 ≤ n) := by omega

#print axioms instances
#print axioms uniform
#print axioms local_bounds
end Fto.Lower.PaletteSupply
