import Fto.AllShells
import Fto.Thin
namespace Fto.HA
open Fto.Algebra Fto.Shell
theorem valid : ∀ c, checks c = true := by
  intro c
  have h := Shell.all c.val (Nat.zero_le _) c.isLt
  have eq : Fin.ofNat 11520 c.val = c := by
    apply Fin.ext
    exact Nat.mod_eq_of_lt c.isLt
  rwa [eq] at h

theorem short : Short := ten valid

theorem oneAnchor (s : State) (hs : within s 11) (w : List Shift) :
    within (run s (w.map move)) 22 :=
  via s hs w (eleven valid w)

theorem sparseAnchor (s : State) (hs : within s 12) (w : List Shift) :
    isTail w ∨ within (run s (w.map move)) 22 :=
  (sparse valid w).imp_right (via s hs w (k:=10))

theorem twoAnchors (s : State) (u v : List Shift)
    (hne : ¬paired u v) (hu : within (run s (u.map move)) 12)
    (hv : within (run s (v.map move)) 12) (w : List Shift) :
    within (run s (w.map move)) 22 :=
  twoWitnesses short s u v hne hu hv w
end Fto.HA
