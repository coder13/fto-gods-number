import Fto.Lower.TrailingCapacity

/-! Arithmetic on the frozen symmetry-aware source weights. The edge fixed
counts, transporter and corner-bank closure are separate native audits. -/
namespace Fto.Lower.EquivariantCapacity
open InvariantFactorCount TrailingCapacity

def weights : List (Nat × Nat) := [(0, 48), (1, 3), (2, 18), (3, 32), (4, 288), (5, 1941), (6, 13563), (7, 85000), (8, 447528), (9, 1593444), (10, 2293690), (11, 557317), (12, 7709), (13, 47)]

def cap (s : Nat) : Nat :=
  ((List.range (s+1)).map fun j => 16^j *
    (countAt (23-j) weights pairs16 corner +
     48 * countAt (23-j) edge center corner)).sum

theorem cap0 : cap 0 = 396947848157489844 := by decide +kernel
theorem cap2 : cap 2 = 7608051491754316532 := by decide +kernel
theorem cap5 : cap 5 = 343214837636039824116 := by decide +kernel
theorem deficit5 : cap 5 < 654336112126691174304 := by decide +kernel

#print axioms cap0
#print axioms cap2
#print axioms cap5
#print axioms deficit5
end Fto.Lower.EquivariantCapacity
