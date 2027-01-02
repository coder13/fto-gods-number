import FingerprintGroup0
import FingerprintGroup1
import FingerprintGroup2
import FingerprintGroup3
import FingerprintGroup4
import FingerprintGroup5
import FingerprintGroup6
import FingerprintGroup7
import FingerprintGroup8
import FingerprintGroup9
import FingerprintGroup10
import FingerprintGroup11

namespace Fto.Construct23.FingerprintOrdering
open Fto Fto.Algebra Fto.Construct23.FingerprintFinite
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000

theorem all_check (n : Nat) (hn : n < 180) : Check n := by
  have h : n / 15 = 0 ∨ n / 15 = 1 ∨ n / 15 = 2 ∨ n / 15 = 3 ∨ n / 15 = 4 ∨ n / 15 = 5 ∨ n / 15 = 6 ∨ n / 15 = 7 ∨ n / 15 = 8 ∨ n / 15 = 9 ∨ n / 15 = 10 ∨ n / 15 = 11 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h
  · exact group0 n (by omega) (by omega)
  · exact group1 n (by omega) (by omega)
  · exact group2 n (by omega) (by omega)
  · exact group3 n (by omega) (by omega)
  · exact group4 n (by omega) (by omega)
  · exact group5 n (by omega) (by omega)
  · exact group6 n (by omega) (by omega)
  · exact group7 n (by omega) (by omega)
  · exact group8 n (by omega) (by omega)
  · exact group9 n (by omega) (by omega)
  · exact group10 n (by omega) (by omega)
  · exact group11 n (by omega) (by omega)

theorem check_at (i : Nat) (hi : i < 11520) :
    (idx (pos (Fin.ofNat 11520 i)) = Fin.ofNat 11520 i ∧
      pos (Fin.ofNat 11520 i) < 11520) ∧
    (i+1 < 11520 → value i < value (i+1)) := by
  have h := all_check (i / 64) (by omega)
  have hh := h ⟨i % 64, by omega⟩
  have e : i / 64 * 64 + i % 64 = i := by omega
  simpa only [e] using hh

theorem value_lt (a b : Nat) (hab : a < b) (hb : b < 11520) :
    value a < value b := by
  induction b with
  | zero => omega
  | succ b ih =>
    by_cases h : a = b
    · subst a
      exact (check_at b (by omega)).2 (by omega)
    · exact Nat.lt_trans (ih (by omega) (by omega))
        ((check_at b (by omega)).2 (by omega))

theorem key_injective : Function.Injective (fun c : Shell.Index => key (Shell.perm c)) := by
  intro c d h
  have ec : Fin.ofNat 11520 c.val = c := by apply Fin.ext; simp
  have ed : Fin.ofNat 11520 d.val = d := by apply Fin.ext; simp
  have hc := (check_at c.val c.isLt).1
  have hd := (check_at d.val d.isLt).1
  rw [ec] at hc
  rw [ed] at hd
  have eq : value (pos c) = value (pos d) := by
    unfold value
    rw [hc.1, hd.1]
    unfold code
    change key (Shell.perm c) = key (Shell.perm d) at h
    rw [h]
  have ep : pos c = pos d := by
    rcases Nat.lt_trichotomy (pos c) (pos d) with hlt | he | hgt
    · have := value_lt _ _ hlt hd.2
      omega
    · exact he
    · have := value_lt _ _ hgt hc.2
      omega
  exact hc.1.symm.trans (by rw [ep, hd.1])

#print axioms key_injective
end Fto.Construct23.FingerprintOrdering
