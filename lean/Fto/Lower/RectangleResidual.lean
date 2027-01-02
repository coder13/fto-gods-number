import Fto.Lower.RectangleData
namespace Fto.Lower.CheckerRectangle
open LegalCoordinates LegalSymmetrySchedule
open RegionMass (domain HasMass)
open Algebra (Shift eWord move)
open BlockLadder (matchesBlock)

def hit (s : Position) := ∃ i ∈ rows, ∃ w : List Shift, eWord w = i.2 ∧
  matchesBlock (run (initialState i.1).val (w.map move)) s.val = true

theorem remainder : HasMass (fun n => domain n ∧ ¬area rows n) 31408133371616452608000 :=
  (RegionMass.residual result.1 result.2).1

theorem rest : upper 23 ↔ ∀ s : Position, ¬hit s → within s.val 23 := by
  constructor
  · exact fun h s _ => h _ s.property
  · intro h s hs
    let t : Position := ⟨s,hs⟩
    by_cases a : hit t
    · obtain ⟨i,e,w⟩ := result.2 _ ((membershipArea rows t).mpr a)
      rw [rank_injective e] at w
      exact (NativeRotation.within_rotation _ t.val 23).mp w
    · exact h t a

def sample : Position := ⟨_,show legal (run solved [3,0,2,1,5,3,4,6]) from ⟨_,rfl⟩⟩

set_option maxRecDepth 8192 in
theorem sampleHit : hit sample :=
  ⟨(1,40),by decide +kernel,[0,2,1,3],by decide +kernel,by decide +kernel⟩

#print axioms remainder
#print axioms rest
#print axioms sampleHit
end Fto.Lower.CheckerRectangle
