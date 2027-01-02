import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check105 : Check 105 := by decide +kernel
theorem check106 : Check 106 := by decide +kernel
theorem check107 : Check 107 := by decide +kernel
theorem check108 : Check 108 := by decide +kernel
theorem check109 : Check 109 := by decide +kernel
theorem check110 : Check 110 := by decide +kernel
theorem check111 : Check 111 := by decide +kernel
theorem check112 : Check 112 := by decide +kernel
theorem check113 : Check 113 := by decide +kernel
theorem check114 : Check 114 := by decide +kernel
theorem check115 : Check 115 := by decide +kernel
theorem check116 : Check 116 := by decide +kernel
theorem check117 : Check 117 := by decide +kernel
theorem check118 : Check 118 := by decide +kernel
theorem check119 : Check 119 := by decide +kernel
theorem group7 (n : Nat) (lo : 105 ≤ n) (hi : n < 120) : Check n := by
  have h : n = 105 ∨ n = 106 ∨ n = 107 ∨ n = 108 ∨ n = 109 ∨ n = 110 ∨ n = 111 ∨ n = 112 ∨ n = 113 ∨ n = 114 ∨ n = 115 ∨ n = 116 ∨ n = 117 ∨ n = 118 ∨ n = 119 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check105
  · exact h ▸ check106
  · exact h ▸ check107
  · exact h ▸ check108
  · exact h ▸ check109
  · exact h ▸ check110
  · exact h ▸ check111
  · exact h ▸ check112
  · exact h ▸ check113
  · exact h ▸ check114
  · exact h ▸ check115
  · exact h ▸ check116
  · exact h ▸ check117
  · exact h ▸ check118
  · exact h ▸ check119
end Fto.Construct23.FingerprintOrdering
