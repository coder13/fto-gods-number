import Std

namespace Fto.ArrivalTailCapacity
-- Frozen numerical inputs. Physical histograms are audited separately.
def balls : List Nat :=
  [1,9,57,345,2073,11969,63777,283888,764355,930631,933088,933120]
def tails : List Nat := [1,8,72,608,4452,29326,166324,692253,2063756]
def starts : List Nat :=
  [1,8,96,1248,16128,208512,2695680,34850304,450551808,5824825344,75304525824,973552214016]
def price (i : Nat) : Nat :=
  ((List.range 9).map fun j => tails.getD j 0 * balls.getD (min 11 (23-i-j)) 0).sum
def cap (k : Nat) : Nat :=
  ((List.range (k+1)).map fun i => starts.getD i 0 * price i).sum
def population : Nat := 11520 * 239500800 * 369600^2 / 12
set_option maxRecDepth 4096
theorem audit : tails.sum * 81 = 239500800 ∧
    cap 10 = 14306263552894595535360 ∧
    population - 2 * cap 10 = 2795606273405688929280 ∧
    population < cap 11 := by decide +kernel

theorem extra (offers : Nat) (h : population ≤ 2 * cap 10 + 933120 * offers) :
    2995977230587373 ≤ offers := by
  rw [audit.2.1] at h
  have hp : population = 31408133379194880000000 := by decide +kernel
  rw [hp] at h
  omega
#print axioms audit
#print axioms extra
end Fto.ArrivalTailCapacity

namespace Fto.ArrivalTailCapacity
-- At length l the optimistic cumulative supply is min released (prior + spellings).
-- The actual schedule can leave slots unused or spend them later.
theorem greedy_step {actual prior added available bound spellings : Nat}
    (old : actual ≤ prior) (sp : added ≤ spellings)
    (slots : actual + added ≤ available) (relax : available ≤ bound) :
    actual + added ≤ min bound (prior + spellings) := by omega

-- Summation by parts on a chronological list of (actual, optimistic, price).
-- A surplus of optimistic slots at an earlier price can pay for later slots.
def Dominates : Nat → Nat → List (Nat × Nat × Nat) → Prop
  | _, _, [] => True
  | s, p, (a,b,q) :: xs => q ≤ p ∧ a ≤ s+b ∧ Dominates (s+b-a) q xs

def cost (f : Nat × Nat × Nat → Nat) (xs : List (Nat × Nat × Nat)) :=
  (xs.map fun x => f x * x.2.2).sum

theorem greedy_cost (xs : List (Nat × Nat × Nat)) (s p : Nat)
    (h : Dominates s p xs) :
    cost Prod.fst xs ≤ s*p + cost (fun x => x.2.1) xs := by
  induction xs generalizing s p with
  | nil => simp [cost]
  | cons x xs ih =>
    obtain ⟨a,b,q⟩ := x
    simp only [Dominates] at h
    have tail := ih _ _ h.2.2
    have e := congrArg (fun n : Nat => n*q) (Nat.sub_add_cancel h.2.1)
    simp only [Nat.add_mul] at e
    have le := Nat.mul_le_mul_left s h.1
    simp only [cost, List.map_cons, List.sum_cons] at *
    omega
#print axioms greedy_cost
end Fto.ArrivalTailCapacity

namespace Fto.ArrivalTailCapacity
def bothSides (k : Nat) (slots : List Nat) : Nat :=
  2 * ((List.range (k+1)).map fun i => starts.getD i 0 *
    ((List.range slots.length).map fun j => slots.getD j 0 *
      balls.getD (min 11 (23-i-j)) 0).sum).sum

set_option maxRecDepth 8192
-- These three frozen schedules have i+j ≤ 22. Longer inputs would need
-- a zero contribution beyond budget, not the truncated subtraction above.
theorem dense_limits :
    bothSides 8 [1,8,96,1248,16128,208512,2451815,15359136,46739640,28890608,949768,608,32]
      = 31174052992117989097472 ∧
    bothSides 9 [1,8,96,1248,14452,115076,735258,3287635,7170254,3360464,99408,95,5]
      = 30452748191712537403712 ∧
    bothSides 10 [1,8,72,608,4452,29326,166324,692253,1408578,636210,18948,19,1]
      = 27079771804893253937728 ∧
    27079771804893253937728 < 30452748191712537403712 ∧
    30452748191712537403712 < 31174052992117989097472 ∧
    31174052992117989097472 < population := by decide +kernel
#print axioms dense_limits
end Fto.ArrivalTailCapacity
