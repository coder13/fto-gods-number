import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check135 : Check 135 := by decide +kernel
theorem check136 : Check 136 := by decide +kernel
theorem check137 : Check 137 := by decide +kernel
theorem check138 : Check 138 := by decide +kernel
theorem check139 : Check 139 := by decide +kernel
theorem check140 : Check 140 := by decide +kernel
theorem check141 : Check 141 := by decide +kernel
theorem check142 : Check 142 := by decide +kernel
theorem check143 : Check 143 := by decide +kernel
theorem check144 : Check 144 := by decide +kernel
theorem check145 : Check 145 := by decide +kernel
theorem check146 : Check 146 := by decide +kernel
theorem check147 : Check 147 := by decide +kernel
theorem check148 : Check 148 := by decide +kernel
theorem check149 : Check 149 := by decide +kernel
theorem group9 (n : Nat) (lo : 135 ≤ n) (hi : n < 150) : Check n := by
  have h : n = 135 ∨ n = 136 ∨ n = 137 ∨ n = 138 ∨ n = 139 ∨ n = 140 ∨ n = 141 ∨ n = 142 ∨ n = 143 ∨ n = 144 ∨ n = 145 ∨ n = 146 ∨ n = 147 ∨ n = 148 ∨ n = 149 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check135
  · exact h ▸ check136
  · exact h ▸ check137
  · exact h ▸ check138
  · exact h ▸ check139
  · exact h ▸ check140
  · exact h ▸ check141
  · exact h ▸ check142
  · exact h ▸ check143
  · exact h ▸ check144
  · exact h ▸ check145
  · exact h ▸ check146
  · exact h ▸ check147
  · exact h ▸ check148
  · exact h ▸ check149
end Fto.Construct23.FingerprintOrdering
