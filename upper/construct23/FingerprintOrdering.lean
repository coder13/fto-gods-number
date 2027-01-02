import FingerprintFinite
import FingerprintData

namespace Fto.Construct23.FingerprintOrdering
open Fto Fto.Algebra Fto.Construct23.FingerprintFinite
open Fto.Construct23.FingerprintData

def unpack (xs : List Nat) (i : Nat) : Nat :=
  ((xs.getD (i / 64) 0) >>> (14 * (i % 64))) % 16384

def idx (i : Nat) : Shell.Index := Fin.ofNat 11520 (unpack order i)
def pos (i : Shell.Index) : Nat := unpack rank i.val

def value (j : Nat) : Nat := code (Shell.perm (idx j))

def Check (block : Nat) : Prop := ∀ j : Fin 64,
  let i := block * 64 + j.val
  (idx (pos (Fin.ofNat 11520 i)) = Fin.ofNat 11520 i ∧
    pos (Fin.ofNat 11520 i) < 11520) ∧ (i+1 < 11520 → value i < value (i+1))

instance (b : Nat) : Decidable (Check b) := by
  unfold Check
  infer_instance
end Fto.Construct23.FingerprintOrdering
