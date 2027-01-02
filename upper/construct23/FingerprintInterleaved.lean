import FingerprintPhysical
import GuardInterleaved

/-! Five-probe certificates for the two independently charged segments. -/
namespace Fto.Construct23.FingerprintInterleaved
open Fto Fto.Algebra Fto.Construct23.ElevenBlocks
open Fto.Construct23.FingerprintFinite Fto.Construct23.FingerprintOrdering
open Fto.Construct23.GuardInterleaved Fto.Construct23.CheckerSideSwap

/-- Recover the entire labelled corner action from a shell entry and the
    five physical probes of the actual word. -/
theorem shell_match (u : List Shift) (c : Shell.Index)
    (h : key (cWord u) = key (Shell.perm c)) : cWord u = Shell.perm c := by
  obtain ⟨d,hd⟩ := Shell.represented HA.valid u
  have hh : key (Shell.perm d) = key (Shell.perm c) := hd ▸ h
  have e := key_injective hh
  exact hd.symm.trans (congrArg Shell.perm e)

/-- A price bit, an edge coordinate, and five probes for each segment
    suffice to certify the full mixed-side path. -/
theorem priced_A_middle_B (r : Fin 12) (head mid : List Move)
    (h k : List Shift) (c c' : Shell.Index) (e e' : Edge)
    (d d' n : Nat) (hd : d < 12) (hd' : d' < 12)
    (hit : (Shell.reach c).testBit (Shell.addr d e) = true)
    (hit' : (Shell.reach c').testBit (Shell.addr d' e') = true)
    (hc : key (cWord h) = key (Shell.perm c)) (he : eWord h = e)
    (hk : key (cWord k) = key (Shell.perm c')) (hek : eWord k = e')
    (cost : head.length + d + mid.length + d' ≤ n) :
    within (run (frame r) (head ++ h.map move ++ mid ++ k.map bmove)) n :=
  GuardInterleaved.priced_A_middle_B r head mid h k c c' e e' d d' n hd hd'
    hit hit' (shell_match h c hc) he (shell_match k c' hk) hek cost

theorem priced_B_middle_A (r : Fin 12) (head mid : List Move)
    (h k : List Shift) (c c' : Shell.Index) (e e' : Edge)
    (d d' n : Nat) (hd : d < 12) (hd' : d' < 12)
    (hit : (Shell.reach c).testBit (Shell.addr d e) = true)
    (hit' : (Shell.reach c').testBit (Shell.addr d' e') = true)
    (hc : key (cWord h) = key (Shell.perm c)) (he : eWord h = e)
    (hk : key (cWord k) = key (Shell.perm c')) (hek : eWord k = e')
    (cost : head.length + d + mid.length + d' ≤ n) :
    within (run (frame r) (head ++ h.map bmove ++ mid ++ k.map move)) n :=
  GuardInterleaved.priced_B_middle_A r head mid h k c c' e e' d d' n hd hd'
    hit hit' (shell_match h c hc) he (shell_match k c' hk) hek cost

#print axioms shell_match
#print axioms priced_A_middle_B
#print axioms priced_B_middle_A
end Fto.Construct23.FingerprintInterleaved
