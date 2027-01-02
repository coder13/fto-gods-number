import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check0 : Check 0 := by decide +kernel
theorem check1 : Check 1 := by decide +kernel
theorem check2 : Check 2 := by decide +kernel
theorem check3 : Check 3 := by decide +kernel
theorem check4 : Check 4 := by decide +kernel
theorem check5 : Check 5 := by decide +kernel
theorem check6 : Check 6 := by decide +kernel
theorem check7 : Check 7 := by decide +kernel
theorem check8 : Check 8 := by decide +kernel
theorem check9 : Check 9 := by decide +kernel
theorem check10 : Check 10 := by decide +kernel
theorem check11 : Check 11 := by decide +kernel
theorem check12 : Check 12 := by decide +kernel
theorem check13 : Check 13 := by decide +kernel
theorem check14 : Check 14 := by decide +kernel
theorem group0 (n : Nat) (lo : 0 ≤ n) (hi : n < 15) : Check n := by
  have h : n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 ∨ n = 6 ∨ n = 7 ∨ n = 8 ∨ n = 9 ∨ n = 10 ∨ n = 11 ∨ n = 12 ∨ n = 13 ∨ n = 14 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check0
  · exact h ▸ check1
  · exact h ▸ check2
  · exact h ▸ check3
  · exact h ▸ check4
  · exact h ▸ check5
  · exact h ▸ check6
  · exact h ▸ check7
  · exact h ▸ check8
  · exact h ▸ check9
  · exact h ▸ check10
  · exact h ▸ check11
  · exact h ▸ check12
  · exact h ▸ check13
  · exact h ▸ check14
end Fto.Construct23.FingerprintOrdering
