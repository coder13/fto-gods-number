import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check150 : Check 150 := by decide +kernel
theorem check151 : Check 151 := by decide +kernel
theorem check152 : Check 152 := by decide +kernel
theorem check153 : Check 153 := by decide +kernel
theorem check154 : Check 154 := by decide +kernel
theorem check155 : Check 155 := by decide +kernel
theorem check156 : Check 156 := by decide +kernel
theorem check157 : Check 157 := by decide +kernel
theorem check158 : Check 158 := by decide +kernel
theorem check159 : Check 159 := by decide +kernel
theorem check160 : Check 160 := by decide +kernel
theorem check161 : Check 161 := by decide +kernel
theorem check162 : Check 162 := by decide +kernel
theorem check163 : Check 163 := by decide +kernel
theorem check164 : Check 164 := by decide +kernel
theorem group10 (n : Nat) (lo : 150 ≤ n) (hi : n < 165) : Check n := by
  have h : n = 150 ∨ n = 151 ∨ n = 152 ∨ n = 153 ∨ n = 154 ∨ n = 155 ∨ n = 156 ∨ n = 157 ∨ n = 158 ∨ n = 159 ∨ n = 160 ∨ n = 161 ∨ n = 162 ∨ n = 163 ∨ n = 164 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check150
  · exact h ▸ check151
  · exact h ▸ check152
  · exact h ▸ check153
  · exact h ▸ check154
  · exact h ▸ check155
  · exact h ▸ check156
  · exact h ▸ check157
  · exact h ▸ check158
  · exact h ▸ check159
  · exact h ▸ check160
  · exact h ▸ check161
  · exact h ▸ check162
  · exact h ▸ check163
  · exact h ▸ check164
end Fto.Construct23.FingerprintOrdering
