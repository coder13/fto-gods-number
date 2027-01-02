import Fto.Lower.EquivariantCapacity

/-! Arithmetic using the frozen labelled-tail distance census. -/
namespace Fto.Lower.TailActionCapacity
open InvariantFactorCount TrailingCapacity EquivariantCapacity

def tails : List Nat := [1, 16, 208, 2688, 34752, 448336, 5772408]

def cap (s : Nat) : Nat :=
  ((List.range (s+1)).map fun j =>
    (tails[j]?.getD 0) *
      (countAt (23-j) weights pairs16 corner +
       48 * countAt (23-j) edge center corner)).sum

theorem five : cap 5 = 160823818189276370548 := by decide +kernel
theorem deficit : cap 5 < 654336112126691174304 := by decide +kernel
theorem six : 654336112126691174304 ≤ cap 6 := by decide +kernel

#print axioms five
#print axioms deficit
#print axioms six
end Fto.Lower.TailActionCapacity
