import MultiArrivalCover

/-! An interface for the five-sticker fingerprint used by the native product
    checker. The decoder round trip is an explicit certificate obligation. -/
namespace Fto.Construct23.CornerFingerprint
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap

/-- The five sites 0,4,8,12,16 in the native first-factor checker,
    expressed as a tip row and tip index. -/
def probes : Fin 5 → Fin 3 × Tip :=
  fun j => ([(1,6),(1,9),(0,4),(0,1),(1,11)] : List (Fin 3 × Tip)).getD j.val (0,0)

def key (f : Tip → Tip) (j : Fin 5) : Nat :=
  (tipSite (probes j).1 (f (probes j).2)).val / 2

theorem probe_sites : ∀ j : Fin 5,
    (tipSite (probes j).1 (probes j).2).val = 4*j.val := by decide +kernel

/-- A decoder need only be verified once for the indexed corner action
    bank. Its round trip suffices to justify key equality in any physical
    frame. It must be checked for every index actually used. -/
theorem same_corner {decode : (Fin 5 → Nat) → Tip → Tip}
    (round : ∀ c : Shell.Index, decode (key (Shell.perm c)) = Shell.perm c)
    {u v : List Shift} (h : key (cWord u) = key (cWord v)) :
    cWord u = cWord v := by
  obtain ⟨c,hc⟩ := Shell.represented HA.valid u
  obtain ⟨d,hd⟩ := Shell.represented HA.valid v
  rw [← hc, ← hd] at h ⊢
  exact (round c).symm.trans ((congrArg decode h).trans (round d))

theorem same_physical {decode : (Fin 5 → Nat) → Tip → Tip}
    (round : ∀ c : Shell.Index, decode (key (Shell.perm c)) = Shell.perm c)
    {u v : List Shift} (hc : key (cWord u) = key (cWord v))
    (he : eWord u = eWord v) (s : State) (hs : bounded s) :
    run s (u.map bmove) = run s (v.map bmove) :=
  same_run (same_corner round hc) he s hs

/-- A small control. This distinguishes the two exceptional corner actions,
    and does not assert injectivity on the full 11,520-entry bank. -/
theorem exceptional_distinct : key id ≠ key flip := by
  intro h
  exact (by decide +kernel : key id 0 ≠ key flip 0) (congrFun h 0)

#print axioms same_physical
end Fto.Construct23.CornerFingerprint
