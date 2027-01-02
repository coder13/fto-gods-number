import Fto.Lower.NearRectangle

namespace Fto.Lower.NormalizedBlock
open LegalCoordinates LegalEdges BlockLadder GlobalCheckerOrbit ExitMenu.Palettes

/-- The reference fixes an edge row and an arbitrary common corner configuration. -/
def Align (ref x y : Position) := SameBase ref y ∧ block x.val y.val

theorem existsAlign (ref x : Position) (h : row x.val = row ref.val) :
    ∃ y, Align ref x y := sameEdgeChoice ref x h

theorem exactKey {ref x y u v : Position} (a : Align ref x u) (b : Align ref y v) :
    block x.val y.val ↔ ranks u = ranks v := by
  constructor
  · intro h
    have same : SameBase u v := fun i hi => (b.1 i hi).trans (a.1 i hi).symm
    exact congrArg ranks (rigid same (blockTrans (blockSymm a.2) (blockTrans h b.2)))
  · intro h
    have inj := (bijection ref).1
    have e := @inj ⟨u,a.1⟩ ⟨v,b.1⟩ h
    have eq : u = v := congrArg Subtype.val e
    subst v
    exact blockTrans a.2 (blockSymm b.2)

/-- Any injectively keyed list of 13-turn arrivals admits one near-full patch per key.
    The chosen arrival can differ for every key. -/
theorem certify (ref : Position) (l : List Position) (f : Position → Position)
    (a : ∀ x ∈ l, Align ref x (f x))
    (d : (l.map (fun x => ranks (f x))).Nodup)
    (price : ∀ x ∈ l, within x.val 13) :
    RegionMass.HasMass (fun n => ∃ x ∈ l, NearBlock.patch x n) (l.length*933088) ∧
    RegionMass.Sound (fun n => ∃ x ∈ l, NearBlock.patch x n) 23 := by
  constructor
  · apply NearRectangle.sumPatches
    have p := List.pairwise_map.mp d
    apply List.Pairwise.imp_of_mem _ p
    intro x y hx hy ne h
    exact ne ((exactKey (a x hx) (a y hy)).mp h)
  · rintro n ⟨x,h,g⟩
    exact NearBlock.sound x (price x h) n g

#print axioms exactKey
#print axioms certify
end Fto.Lower.NormalizedBlock
