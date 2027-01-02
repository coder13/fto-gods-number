import Std

/-! Necessary nondecreasing steps for a route with a unit-slope projection.
The input mass and normalized word census are separate hypotheses. -/
namespace Fto.Lower.EdgeProgress

def stalls (d : Nat) : List Nat → Nat
  | [] => 0
  | x::xs => (if d ≤ x then 1 else 0) + stalls x xs

def slope (d : Nat) : List Nat → Prop
  | [] => d = 0
  | x::xs => x ≤ d + 1 ∧ slope x xs

theorem length_le (d : Nat) (xs : List Nat) (h : slope d xs) :
    xs.length ≤ d + 2 * stalls d xs := by
  induction xs generalizing d with
  | nil => simp
  | cons x xs ih =>
    rw [slope] at h
    have := ih x h.2
    rw [List.length_cons, stalls]
    split <;> omega

theorem need (d k : Nat) (xs : List Nat) (h : slope d xs)
    (long : d + 2*k < xs.length + 2) : k ≤ stalls d xs := by
  have := length_le d xs h
  omega

theorem six (d : Nat) (xs : List Nat) (h : slope d xs)
    (near : d ≤ 9) (long : 20 ≤ xs.length) : 6 ≤ stalls d xs :=
  need d 6 xs h (by omega)

theorem seven (d : Nat) (xs : List Nat) (h : slope d xs)
    (near : d ≤ 7) (long : 20 ≤ xs.length) : 7 ≤ stalls d xs :=
  need d 7 xs h (by omega)

theorem mass (near short hard : Nat)
    (partition : near ≤ short + 576 * hard)
    (large : (239500800-246924-288)*11520*369600^2 ≤ near)
    (small : short ≤ 12*1774249428572784102177) :
    616697178552588597872 ≤ hard := by omega

#print axioms length_le
#print axioms six
#print axioms seven
#print axioms mass
end Fto.Lower.EdgeProgress
