import Fto.Lower.InvariantFactorCount

/-! Cost-aware union bound for trailing arbitrary moves. All concrete
inventories are frozen native census inputs. No disjointness is assumed. -/
namespace Fto.Lower.TrailingCapacity
open InvariantFactorCount

def countAt (b : Nat) (a v k : List (Nat × Nat)) : Nat :=
  (a.map fun x => (v.map fun y => (k.map fun z =>
    if x.1 + y.1 + z.1 ≤ b then x.2 * y.2 * z.2 else 0).sum).sum).sum

def base (b : Nat) : Nat := countAt b edge pairs16 corner + countAt b edge center corner

def trailing (s : Nat) : Nat :=
  ((List.range (s+1)).map fun j => 16^j * base (23-j)).sum

theorem base23 : base 23 = 18587459104305564142 := by decide +kernel
theorem one : trailing 1 = 91727315559564506606 := by decide +kernel
theorem two : trailing 2 = 348032618166024886254 := by decide +kernel
theorem two_deficit : trailing 2 < 654336112126691174304 := by decide +kernel
theorem three_vacuous : 654336112126691174304 ≤ trailing 3 := by decide +kernel

#print axioms base23
#print axioms one
#print axioms two
#print axioms two_deficit
end Fto.Lower.TrailingCapacity
