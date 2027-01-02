import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check75 : Check 75 := by decide +kernel
theorem check76 : Check 76 := by decide +kernel
theorem check77 : Check 77 := by decide +kernel
theorem check78 : Check 78 := by decide +kernel
theorem check79 : Check 79 := by decide +kernel
theorem check80 : Check 80 := by decide +kernel
theorem check81 : Check 81 := by decide +kernel
theorem check82 : Check 82 := by decide +kernel
theorem check83 : Check 83 := by decide +kernel
theorem check84 : Check 84 := by decide +kernel
theorem check85 : Check 85 := by decide +kernel
theorem check86 : Check 86 := by decide +kernel
theorem check87 : Check 87 := by decide +kernel
theorem check88 : Check 88 := by decide +kernel
theorem check89 : Check 89 := by decide +kernel
theorem group5 (n : Nat) (lo : 75 ≤ n) (hi : n < 90) : Check n := by
  have h : n = 75 ∨ n = 76 ∨ n = 77 ∨ n = 78 ∨ n = 79 ∨ n = 80 ∨ n = 81 ∨ n = 82 ∨ n = 83 ∨ n = 84 ∨ n = 85 ∨ n = 86 ∨ n = 87 ∨ n = 88 ∨ n = 89 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check75
  · exact h ▸ check76
  · exact h ▸ check77
  · exact h ▸ check78
  · exact h ▸ check79
  · exact h ▸ check80
  · exact h ▸ check81
  · exact h ▸ check82
  · exact h ▸ check83
  · exact h ▸ check84
  · exact h ▸ check85
  · exact h ▸ check86
  · exact h ▸ check87
  · exact h ▸ check88
  · exact h ▸ check89
end Fto.Construct23.FingerprintOrdering
