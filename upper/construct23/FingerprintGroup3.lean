import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check45 : Check 45 := by decide +kernel
theorem check46 : Check 46 := by decide +kernel
theorem check47 : Check 47 := by decide +kernel
theorem check48 : Check 48 := by decide +kernel
theorem check49 : Check 49 := by decide +kernel
theorem check50 : Check 50 := by decide +kernel
theorem check51 : Check 51 := by decide +kernel
theorem check52 : Check 52 := by decide +kernel
theorem check53 : Check 53 := by decide +kernel
theorem check54 : Check 54 := by decide +kernel
theorem check55 : Check 55 := by decide +kernel
theorem check56 : Check 56 := by decide +kernel
theorem check57 : Check 57 := by decide +kernel
theorem check58 : Check 58 := by decide +kernel
theorem check59 : Check 59 := by decide +kernel
theorem group3 (n : Nat) (lo : 45 ≤ n) (hi : n < 60) : Check n := by
  have h : n = 45 ∨ n = 46 ∨ n = 47 ∨ n = 48 ∨ n = 49 ∨ n = 50 ∨ n = 51 ∨ n = 52 ∨ n = 53 ∨ n = 54 ∨ n = 55 ∨ n = 56 ∨ n = 57 ∨ n = 58 ∨ n = 59 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check45
  · exact h ▸ check46
  · exact h ▸ check47
  · exact h ▸ check48
  · exact h ▸ check49
  · exact h ▸ check50
  · exact h ▸ check51
  · exact h ▸ check52
  · exact h ▸ check53
  · exact h ▸ check54
  · exact h ▸ check55
  · exact h ▸ check56
  · exact h ▸ check57
  · exact h ▸ check58
  · exact h ▸ check59
end Fto.Construct23.FingerprintOrdering
