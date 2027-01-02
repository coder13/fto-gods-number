import Fto.Lower.LegalCentrePalettes
import Fto.Lower.LegalCornerIndex
import Fto.Lower.LegalEdges

/-! Necessary physical coordinates for the target schedule. -/
namespace Fto.Lower.PhysicalCoordinates
open Fto Fto.Fibre
open Fto.Lower.LegalCentrePalettes

def cornerRow (s : State) (i : Fin 24) : Nat :=
  s ⟨i.val, by have := i.isLt; omega⟩

theorem partition (i : Site) : i.val < 24 ∨
    (∃ j, LegalEdges.site j = i) ∨ i ∈ nativeSites false ∨ i ∈ nativeSites true := by
  have h : ∀ i : Site, i.val < 24 ∨
      (∃ j, LegalEdges.site j = i) ∨ i ∈ nativeSites false ∨ i ∈ nativeSites true := by
    decide +kernel
  exact h i

/-- No physical sticker is omitted by the four coordinate blocks. -/
theorem ext {s t : State}
    (hc : ∀ i : Fin 24, cornerRow s i = cornerRow t i)
    (he : LegalEdges.row s = LegalEdges.row t)
    (ha : ∀ i ∈ nativeSites false, s i = t i)
    (hb : ∀ i ∈ nativeSites true, s i = t i) : s = t := by
  funext i
  rcases partition i with h | ⟨j,h⟩ | h | h
  · exact hc ⟨i.val,h⟩
  · subst i
    exact congrFun he j
  · exact ha i h
  · exact hb i h

def coordinates (s : State) (hs : legal s) :=
  (cornerRow s, LegalEdges.row s, paletteRank s hs false, paletteRank s hs true)

theorem coordinates_injective {s t : State} (hs : legal s) (ht : legal t)
    (h : coordinates s hs = coordinates t ht) : s = t := by
  have hc := congrArg Prod.fst h
  have he := congrArg (fun x => x.2.1) h
  have ha := congrArg (fun x => x.2.2.1) h
  have hb := congrArg (fun x => x.2.2.2) h
  exact ext (congrFun hc) he (paletteRank_injective hs ht false ha)
    (paletteRank_injective hs ht true hb)

end Fto.Lower.PhysicalCoordinates
#print axioms Fto.Lower.PhysicalCoordinates.coordinates_injective
