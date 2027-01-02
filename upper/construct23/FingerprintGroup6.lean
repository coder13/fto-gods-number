import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check90 : Check 90 := by decide +kernel
theorem check91 : Check 91 := by decide +kernel
theorem check92 : Check 92 := by decide +kernel
theorem check93 : Check 93 := by decide +kernel
theorem check94 : Check 94 := by decide +kernel
theorem check95 : Check 95 := by decide +kernel
theorem check96 : Check 96 := by decide +kernel
theorem check97 : Check 97 := by decide +kernel
theorem check98 : Check 98 := by decide +kernel
theorem check99 : Check 99 := by decide +kernel
theorem check100 : Check 100 := by decide +kernel
theorem check101 : Check 101 := by decide +kernel
theorem check102 : Check 102 := by decide +kernel
theorem check103 : Check 103 := by decide +kernel
theorem check104 : Check 104 := by decide +kernel
theorem group6 (n : Nat) (lo : 90 ≤ n) (hi : n < 105) : Check n := by
  have h : n = 90 ∨ n = 91 ∨ n = 92 ∨ n = 93 ∨ n = 94 ∨ n = 95 ∨ n = 96 ∨ n = 97 ∨ n = 98 ∨ n = 99 ∨ n = 100 ∨ n = 101 ∨ n = 102 ∨ n = 103 ∨ n = 104 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check90
  · exact h ▸ check91
  · exact h ▸ check92
  · exact h ▸ check93
  · exact h ▸ check94
  · exact h ▸ check95
  · exact h ▸ check96
  · exact h ▸ check97
  · exact h ▸ check98
  · exact h ▸ check99
  · exact h ▸ check100
  · exact h ▸ check101
  · exact h ▸ check102
  · exact h ▸ check103
  · exact h ▸ check104
end Fto.Construct23.FingerprintOrdering
