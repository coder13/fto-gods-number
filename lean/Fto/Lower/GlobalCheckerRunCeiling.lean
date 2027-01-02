import Std

/-! Cost convolution for alternating checkerboard runs.
The histogram and position census are separate native inputs. This file
checks the arithmetic of the resulting upper bounds. -/
namespace Fto.Lower.GlobalCheckerRunCeiling

def hist : List Nat := [1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]

def extend (row : List Nat) : List Nat :=
  (List.range 24).map fun d =>
    ((List.range (min d 11)).map fun j =>
      row.getD (d-j-1) 0 * hist.getD (j+1) 0).sum

def tupleCounts (k : Nat) : List Nat :=
  (List.range k).foldl (fun row _ => extend row) (1 :: List.replicate 23 0)

def bound (k : Nat) : Nat := 1 +
  ((List.range k).map fun j => 2 * (tupleCounts (j+1)).sum).sum

theorem three : bound 3 = 815484247886983459 := by decide +kernel
theorem four : bound 4 = 251272863672712877219 := by decide +kernel
theorem five : bound 5 = 6783024195561284519843 := by decide +kernel
theorem fiveBelowPopulation : bound 5 < 31408133379194880000000 := by
  rw [five]
  decide

end Fto.Lower.GlobalCheckerRunCeiling
