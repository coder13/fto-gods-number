import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check15 : Check 15 := by decide +kernel
theorem check16 : Check 16 := by decide +kernel
theorem check17 : Check 17 := by decide +kernel
theorem check18 : Check 18 := by decide +kernel
theorem check19 : Check 19 := by decide +kernel
theorem check20 : Check 20 := by decide +kernel
theorem check21 : Check 21 := by decide +kernel
theorem check22 : Check 22 := by decide +kernel
theorem check23 : Check 23 := by decide +kernel
theorem check24 : Check 24 := by decide +kernel
theorem check25 : Check 25 := by decide +kernel
theorem check26 : Check 26 := by decide +kernel
theorem check27 : Check 27 := by decide +kernel
theorem check28 : Check 28 := by decide +kernel
theorem check29 : Check 29 := by decide +kernel
theorem group1 (n : Nat) (lo : 15 ≤ n) (hi : n < 30) : Check n := by
  have h : n = 15 ∨ n = 16 ∨ n = 17 ∨ n = 18 ∨ n = 19 ∨ n = 20 ∨ n = 21 ∨ n = 22 ∨ n = 23 ∨ n = 24 ∨ n = 25 ∨ n = 26 ∨ n = 27 ∨ n = 28 ∨ n = 29 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check15
  · exact h ▸ check16
  · exact h ▸ check17
  · exact h ▸ check18
  · exact h ▸ check19
  · exact h ▸ check20
  · exact h ▸ check21
  · exact h ▸ check22
  · exact h ▸ check23
  · exact h ▸ check24
  · exact h ▸ check25
  · exact h ▸ check26
  · exact h ▸ check27
  · exact h ▸ check28
  · exact h ▸ check29
end Fto.Construct23.FingerprintOrdering
