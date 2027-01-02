import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check120 : Check 120 := by decide +kernel
theorem check121 : Check 121 := by decide +kernel
theorem check122 : Check 122 := by decide +kernel
theorem check123 : Check 123 := by decide +kernel
theorem check124 : Check 124 := by decide +kernel
theorem check125 : Check 125 := by decide +kernel
theorem check126 : Check 126 := by decide +kernel
theorem check127 : Check 127 := by decide +kernel
theorem check128 : Check 128 := by decide +kernel
theorem check129 : Check 129 := by decide +kernel
theorem check130 : Check 130 := by decide +kernel
theorem check131 : Check 131 := by decide +kernel
theorem check132 : Check 132 := by decide +kernel
theorem check133 : Check 133 := by decide +kernel
theorem check134 : Check 134 := by decide +kernel
theorem group8 (n : Nat) (lo : 120 ≤ n) (hi : n < 135) : Check n := by
  have h : n = 120 ∨ n = 121 ∨ n = 122 ∨ n = 123 ∨ n = 124 ∨ n = 125 ∨ n = 126 ∨ n = 127 ∨ n = 128 ∨ n = 129 ∨ n = 130 ∨ n = 131 ∨ n = 132 ∨ n = 133 ∨ n = 134 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check120
  · exact h ▸ check121
  · exact h ▸ check122
  · exact h ▸ check123
  · exact h ▸ check124
  · exact h ▸ check125
  · exact h ▸ check126
  · exact h ▸ check127
  · exact h ▸ check128
  · exact h ▸ check129
  · exact h ▸ check130
  · exact h ▸ check131
  · exact h ▸ check132
  · exact h ▸ check133
  · exact h ▸ check134
end Fto.Construct23.FingerprintOrdering
