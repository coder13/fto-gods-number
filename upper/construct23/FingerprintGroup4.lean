import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check60 : Check 60 := by decide +kernel
theorem check61 : Check 61 := by decide +kernel
theorem check62 : Check 62 := by decide +kernel
theorem check63 : Check 63 := by decide +kernel
theorem check64 : Check 64 := by decide +kernel
theorem check65 : Check 65 := by decide +kernel
theorem check66 : Check 66 := by decide +kernel
theorem check67 : Check 67 := by decide +kernel
theorem check68 : Check 68 := by decide +kernel
theorem check69 : Check 69 := by decide +kernel
theorem check70 : Check 70 := by decide +kernel
theorem check71 : Check 71 := by decide +kernel
theorem check72 : Check 72 := by decide +kernel
theorem check73 : Check 73 := by decide +kernel
theorem check74 : Check 74 := by decide +kernel
theorem group4 (n : Nat) (lo : 60 ≤ n) (hi : n < 75) : Check n := by
  have h : n = 60 ∨ n = 61 ∨ n = 62 ∨ n = 63 ∨ n = 64 ∨ n = 65 ∨ n = 66 ∨ n = 67 ∨ n = 68 ∨ n = 69 ∨ n = 70 ∨ n = 71 ∨ n = 72 ∨ n = 73 ∨ n = 74 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check60
  · exact h ▸ check61
  · exact h ▸ check62
  · exact h ▸ check63
  · exact h ▸ check64
  · exact h ▸ check65
  · exact h ▸ check66
  · exact h ▸ check67
  · exact h ▸ check68
  · exact h ▸ check69
  · exact h ▸ check70
  · exact h ▸ check71
  · exact h ▸ check72
  · exact h ▸ check73
  · exact h ▸ check74
end Fto.Construct23.FingerprintOrdering
