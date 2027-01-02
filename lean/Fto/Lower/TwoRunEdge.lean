import Std
namespace Fto.Lower.TwoRunEdge

theorem price (k : Nat) (xs : List Nat) :
    xs.sum ≤ xs.length*k + (xs.map (fun x => x-k)).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.sum_cons, List.length_cons, List.map_cons, Nat.add_mul, Nat.one_mul]
    omega

-- The two hypotheses are numerical bounds on the offers, not table proofs.
theorem edge255571 (xs : List Nat)
    (covers : 1573679923200000 ≤ 991490008825576 + xs.sum)
    (excess : (xs.map (fun x => x-416682)).sum ≤ 4849951771156) :
    1385564922 ≤ xs.length := by
  have := price 416682 xs
  omega
#print axioms edge255571
end Fto.Lower.TwoRunEdge
