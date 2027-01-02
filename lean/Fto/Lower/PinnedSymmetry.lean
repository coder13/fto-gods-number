import Fto.Lower.RotationPopulation
import Fto.Lower.LegalOrbitSchedule

namespace Fto.Lower.PinnedSymmetry
open LegalCoordinates RotationPopulation LegalSymmetrySchedule
set_option maxHeartbeats 1600000

def frameOf (r : Fin 12) : Fin 12 :=
  (#[0,4,3,8,7,5,11,9,10,6,1,2] : Array (Fin 12))[r.val]!

theorem allFrames : ∀ r : Fin 12, ∃ t, frameOf t = r := by decide +kernel

theorem sites : ∀ (r : Fin 12) (c : Fin 48) (i : Site),
    Symmetry.pos (r,c) i = Symmetry.pos (0,c) (NativeRotation.rot (frameOf r) i) := by
  decide +kernel

def change (s : Position) (c : Fin 48) : Position :=
  ⟨_,LegalOrbitSchedule.image_legal s.property (0,c)⟩

theorem factor (s : Position) (r : Fin 12) (c : Fin 48) :
    Symmetry.act (r,c) s.val = (rotate (frameOf r) (change s c)).val := by
  funext i
  exact congrArg (fun j => Symmetry.col (r,c) (s.val j)) (sites r c i)

theorem decomposition (s t : Position) :
    Related s t ↔ ∃ c : Fin 48, normalize (change s c) = normalize t := by
  constructor
  · rintro ⟨⟨r,c⟩,h⟩
    exact ⟨c,(normalize_iff _ _).mpr ⟨frameOf r,Subtype.ext ((factor s r c).symm.trans h)⟩⟩
  · rintro ⟨c,h⟩
    obtain ⟨r,hr⟩ := (normalize_iff _ _).mp h
    obtain ⟨u,rfl⟩ := allFrames r
    exact ⟨(u,c),(factor s u c).trans (congrArg Subtype.val hr)⟩

#print axioms decomposition
end Fto.Lower.PinnedSymmetry
