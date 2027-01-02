import FingerprintOrdering
namespace Fto.Construct23.FingerprintOrdering
set_option maxRecDepth 100000
set_option maxHeartbeats 0
theorem check30 : Check 30 := by decide +kernel
theorem check31 : Check 31 := by decide +kernel
theorem check32 : Check 32 := by decide +kernel
theorem check33 : Check 33 := by decide +kernel
theorem check34 : Check 34 := by decide +kernel
theorem check35 : Check 35 := by decide +kernel
theorem check36 : Check 36 := by decide +kernel
theorem check37 : Check 37 := by decide +kernel
theorem check38 : Check 38 := by decide +kernel
theorem check39 : Check 39 := by decide +kernel
theorem check40 : Check 40 := by decide +kernel
theorem check41 : Check 41 := by decide +kernel
theorem check42 : Check 42 := by decide +kernel
theorem check43 : Check 43 := by decide +kernel
theorem check44 : Check 44 := by decide +kernel
theorem group2 (n : Nat) (lo : 30 ≤ n) (hi : n < 45) : Check n := by
  have h : n = 30 ∨ n = 31 ∨ n = 32 ∨ n = 33 ∨ n = 34 ∨ n = 35 ∨ n = 36 ∨ n = 37 ∨ n = 38 ∨ n = 39 ∨ n = 40 ∨ n = 41 ∨ n = 42 ∨ n = 43 ∨ n = 44 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact h ▸ check30
  · exact h ▸ check31
  · exact h ▸ check32
  · exact h ▸ check33
  · exact h ▸ check34
  · exact h ▸ check35
  · exact h ▸ check36
  · exact h ▸ check37
  · exact h ▸ check38
  · exact h ▸ check39
  · exact h ▸ check40
  · exact h ▸ check41
  · exact h ▸ check42
  · exact h ▸ check43
  · exact h ▸ check44
end Fto.Construct23.FingerprintOrdering
