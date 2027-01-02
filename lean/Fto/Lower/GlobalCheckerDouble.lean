import Fto.Lower.GlobalCheckerSame

/-! Both centre rows prescribed by the visible corners. The native
enumeration, invariance under the physical symmetries and the complete
family ledger are inputs to the arithmetic below. -/
namespace Fto.Lower.GlobalCheckerDouble
open GlobalCheckerCross

section
variable {X Y : Type} (g : Group X) (row : X → Y)
local infixl:70 " ⬝ " => g.mul
local prefix:80 "~ " => g.inv

/-- In an AB construction undo the final corner action on A.
The resulting row determines the product of first and middle corners. -/
theorem removeRight (act : Y → X → Y) (normal : ∀ y d, act (row y) d = row (y ⬝ d))
    (undo : ∀ x d, act (act x d) (~d) = x) (u : Y) (c t d : X) :
    act u d = row (c ⬝ t ⬝ d) ↔ u = row (c ⬝ t) := by
  rw [← normal]
  constructor
  · intro h
    simpa only [undo] using congrArg (fun z => act z (~d)) h
  · intro h
    rw [h]

theorem forcedFirst (inj : Function.Injective row) (c t k : X)
    (observed : row (c ⬝ t) = row k) : c = k ⬝ ~t := by
  rw [← inj observed, g.undo]

theorem forcedLast (inj : Function.Injective row) (k d y : X)
    (observed : row (k ⬝ d) = row y) : d = ~k ⬝ y := by
  rw [← inj observed, g.cancel']

/-- For an AA middle the native evolution keeps t⁻¹v. Conjugating
it by k = ct is equivalent to conjugating vt⁻¹ by c. -/
theorem aa (c t v : X) :
    GlobalCheckerSame.conjBy g (c ⬝ t) (~t ⬝ v) =
    GlobalCheckerSame.conjBy g c (v ⬝ ~t) := by
  simp only [GlobalCheckerSame.conjBy,g.invert,g.assoc,g.cancel]

end

structure Tier where
  order : Nat
  count : Nat
  ledger : Nat
  screen : Nat
  shared : Nat

def tiers : List Tier := [
  ⟨1,4789926624,8,21185236,0⟩,
  ⟨2,176078,2,666,0⟩,
  ⟨3,2856,14,105,5⟩,
  ⟨4,1376,0,15,0⟩,
  ⟨6,106,0,5,0⟩,
  ⟨8,166,166,4,4⟩,
  ⟨12,8,8,1,1⟩,
  ⟨16,28,28,0,0⟩,
  ⟨24,2,2,0,0⟩,
  ⟨48,4,4,1,1⟩]

def rest (r : Tier) := r.count + r.shared - (r.ledger + r.screen)
def orbits (f : Tier → Nat) := (tiers.map f).sum
def population (f : Tier → Nat) := orbits fun r => (48 / r.order) * f r

theorem remainder (r : Tier) (miss : Nat)
    (partition : miss + r.ledger + r.screen = r.count + r.shared) :
    miss = rest r := by unfold rest; omega

set_option maxRecDepth 2048 in
set_option maxHeartbeats 2000000 in
theorem arithmetic :
    orbits Tier.count = 4790107248 ∧ population Tier.count = 239500800 * 11520 / 12 ∧
    orbits Tier.screen = 21186033 ∧ population Tier.screen = 1016909241 ∧
    orbits Tier.ledger = 232 ∧ population Tier.ledger = 1776 ∧
    orbits Tier.shared = 11 ∧ population Tier.shared = 109 ∧
    orbits rest = 4768920994 ∧ population rest = 228903857092 ∧
    orbits (fun r => if 6 ≤ r.order then rest r else 0) = 101 ∧
    orbits (fun r => if 4 ≤ r.order then rest r else 0) = 1462 := by decide +kernel

/-- Additional disjoint solutions from the separate positive replay.
The count uses the externally checked binding to the tier and index. -/
theorem afterReplay :
    orbits rest - 56 - 19 = 4768920919 ∧
    population rest - 56 * (48 / 4) - 19 * (48 / 6) = 228903856268 ∧
    1462 - 56 - 19 = 1387 ∧ 101 - 19 = 82 := by decide +kernel

#print axioms removeRight
#print axioms forcedFirst
#print axioms forcedLast
#print axioms aa
#print axioms remainder
#print axioms arithmetic
#print axioms afterReplay
end Fto.Lower.GlobalCheckerDouble
