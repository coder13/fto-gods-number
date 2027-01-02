import Fto.Model

/-! Counts of locally normal scrambles using a fixed face subset.
These are word counts and upper bounds on distinct positions. -/
namespace Fto.Lower.GlobalCheckerFaceVolume
set_option maxHeartbeats 2000000000

def opposite (a b : Nat) : Bool :=
  [(0,7),(1,6),(2,3),(4,5)].any fun p =>
    (a%8 == p.1 && b%8 == p.2) || (a%8 == p.2 && b%8 == p.1)

theorem commuting : ∀ a b : Move,
    (∀ i : Site, src a (src b i) = src b (src a i)) ↔
      a.val%8 = b.val%8 ∨ opposite a.val b.val = true := by
  decide +kernel

def allowed (a b : Nat) : Bool :=
  decide (a%8 ≠ b%8) && (decide (a%8 < b%8) || !(opposite a b))

def layer (mask : Nat) : Nat → List Nat
  | 0 => []
  | 1 => (List.range 16).map fun a => if mask.testBit (a%8) then 1 else 0
  | n+2 =>
    let v := layer mask (n+1)
    (List.range 16).map fun b =>
      if mask.testBit (b%8) then
        ((List.range 16).map fun a => if allowed a b then v[a]! else 0).sum
      else 0

def through (mask : Nat) : Nat → Nat
  | 0 => 1
  | n+1 => through mask n + (layer mask (n+1)).sum

theorem fiveFaces : through 61 23 = 67368214791636204307 := by decide +kernel
theorem sixFaces : through 95 23 = 26806379578134428509453 := by decide +kernel
theorem sixFaceShortfall :
    through 95 23 < 31408133379194880000000 := by
  rw [sixFaces]
  decide

end Fto.Lower.GlobalCheckerFaceVolume
