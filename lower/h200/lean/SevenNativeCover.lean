import SevenOrbitCover
import SevenNativeSymmetry

namespace Fto.Lower.SevenNativeCover
open Fto Fto.Lower.SevenNativeSymmetry

def nativeAct (j : Fin 30) (s : State) : State := fun p =>
  readSite (row j).colours
    (Fin.ofNat 60 (s (Fin.ofNat 60 (readSite (row j).sites p))))

theorem agrees (j : Fin 30) (s : State) (hs : ∀ p, s p < 60) :
    nativeAct j s = Symmetry.act (action j) s := by
  funext p
  have hp : Fin.ofNat 60 (readSite (row j).sites p) = Symmetry.pos (action j) p := by
    apply Fin.ext
    have h := (tables j p).1
    change readSite (row j).sites p % 60 = (Symmetry.pos (action j) p).val
    rw [← h, Nat.mod_eq_of_lt (Symmetry.pos (action j) p).isLt]
  unfold nativeAct Symmetry.act
  rw [hp]
  have hc := (tables j (⟨s (Symmetry.pos (action j) p), hs _⟩ : Site)).2
  have e : Fin.ofNat 60 (s (Symmetry.pos (action j) p)) =
      (⟨s (Symmetry.pos (action j) p), hs _⟩ : Site) :=
    Fin.ext (Nat.mod_eq_of_lt (hs _))
  rw [e]
  exact hc.symm

theorem image (k : Fin 7) (i : Fin 11520) (j : Fin 30) :
    within (nativeAct j (Fibre.join (SevenOrbitCover.base k) (Fibre.corner i))) 23 := by
  have h := SevenOrbitCover.source k i
  rw [agrees j _ (TargetSlack.withinBounded h)]
  exact SevenOrbitCover.image k i (action j)

end Fto.Lower.SevenNativeCover
#print axioms Fto.Lower.SevenNativeCover.image
