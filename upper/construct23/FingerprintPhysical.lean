import FingerprintVerified
import CheckerSideSwap

/-! Unconditional physical replay from the verified five-probe certificate. -/
namespace Fto.Construct23.FingerprintPhysical
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.FingerprintFinite Fto.Construct23.FingerprintOrdering

/-- The five probes determine the full corner action for generated words. -/
theorem same_corner {u v : List Shift} (h : key (cWord u) = key (cWord v)) :
    cWord u = cWord v := by
  obtain ⟨c,hc⟩ := Shell.represented HA.valid u
  obtain ⟨d,hd⟩ := Shell.represented HA.valid v
  rw [← hc, ← hd] at h ⊢
  have e := key_injective h
  rw [e]

/-- The edge trits and the five corner probes suffice for physical equality
    on every bounded state, including repeated center colors. -/
theorem same_physical {u v : List Shift} (hc : key (cWord u) = key (cWord v))
    (he : eWord u = eWord v) (s : State) (hs : bounded s) :
    run s (u.map bmove) = run s (v.map bmove) :=
  same_run (same_corner hc) he s hs

#print axioms same_corner
#print axioms same_physical
end Fto.Construct23.FingerprintPhysical
