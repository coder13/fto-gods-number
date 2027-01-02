import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check165 : Check 165 := by decide +kernel
theorem check166 : Check 166 := by decide +kernel
theorem check167 : Check 167 := by decide +kernel
theorem check168 : Check 168 := by decide +kernel
theorem check169 : Check 169 := by decide +kernel
theorem check170 : Check 170 := by decide +kernel
theorem check171 : Check 171 := by decide +kernel
theorem check172 : Check 172 := by decide +kernel
theorem check173 : Check 173 := by decide +kernel
theorem check174 : Check 174 := by decide +kernel
theorem check175 : Check 175 := by decide +kernel
theorem check176 : Check 176 := by decide +kernel
theorem check177 : Check 177 := by decide +kernel
theorem check178 : Check 178 := by decide +kernel
theorem check179 : Check 179 := by decide +kernel
theorem group11 (n : Nat) (lo : 165 ≤ n) (hi : n < 180) : Check n := by
  have h : n = 165 ∨ n = 166 ∨ n = 167 ∨ n = 168 ∨ n = 169 ∨ n = 170 ∨ n = 171 ∨ n = 172 ∨ n = 173 ∨ n = 174 ∨ n = 175 ∨ n = 176 ∨ n = 177 ∨ n = 178 ∨ n = 179 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check165
  · exact h ▸ check166
  · exact h ▸ check167
  · exact h ▸ check168
  · exact h ▸ check169
  · exact h ▸ check170
  · exact h ▸ check171
  · exact h ▸ check172
  · exact h ▸ check173
  · exact h ▸ check174
  · exact h ▸ check175
  · exact h ▸ check176
  · exact h ▸ check177
  · exact h ▸ check178
  · exact h ▸ check179
end Fto.Construct23.FingerprintOrdering
