import Fto.Lower.DoubleRectangleData
import Fto.Lower.RectangleData
namespace Fto.Lower.CheckerRectangle.Double

def embed (x : CheckerRectangle.Input) : Input := ((x.1,0),x.2)

set_option maxRecDepth 24000 in
theorem subrows : rows.filter (fun x => x.1.2 == 0) = CheckerRectangle.rows.map embed :=
  by decide +kernel

theorem extendsArea (n : Nat) (h : CheckerRectangle.area CheckerRectangle.rows n) :
    area rows n := by
  obtain ⟨t,⟨i,hi,e⟩,ht⟩ := h
  have mem : embed i ∈ rows.filter (fun x => x.1.2 == 0) := by
    rw [subrows]
    exact List.mem_map.mpr ⟨i,hi,rfl⟩
  refine ⟨t,⟨embed i,(List.mem_filter.mp mem).1,?_⟩,ht⟩
  have eq : start (i.1,0) = initialState i.1 := by
    apply Subtype.ext
    change run solved (initialWord i.1 ++ initialWord 0) = _
    rw [show initialWord 0 = [] from rfl,List.append_nil]
    rfl
  change Entry (start (i.1,0)) i.2 t
  rwa [eq]

#print axioms extendsArea
end Fto.Lower.CheckerRectangle.Double
