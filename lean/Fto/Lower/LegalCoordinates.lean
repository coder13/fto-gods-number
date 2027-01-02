import Fto.Lower.LegalEdges
import Fto.Lower.LegalCentrePalettes
import Fto.Lower.LegalCornerIndex
import Fto.Lower.PermutationIndex

/-! A finite coordinate embedding of every legal physical position.
The edge coordinate is a factoradic rank of the native permutation.
No enumeration of the Cartesian product is performed. -/
namespace Fto.Lower.LegalCoordinates
set_option maxHeartbeats 600000
open Fto Fto.Fibre
open Fto.Lower.LegalCentrePalettes

abbrev Position := {s : State // legal s}

theorem edge_catalogue_bound : PermutationIndex.factorial 12 = 479001600 := by
  decide +kernel

def edgeName (s : State) (hs : legal s) (i : Fin 12) : Fin 12 :=
  ⟨LegalEdges.row s i - 24, by
    have h := LegalEdges.legal_range hs i
    omega⟩

theorem edgeName_injective (s : State) (hs : legal s) :
    Function.Injective (edgeName s hs) := by
  intro i j h
  have hv := congrArg (fun q : Fin 12 => q.val) h
  change LegalEdges.row s i - 24 = LegalEdges.row s j - 24 at hv
  have hi := (LegalEdges.legal_range hs i).1
  have hj := (LegalEdges.legal_range hs j).1
  apply LegalEdges.legal_injective hs
  omega

def edgeRank (s : State) (hs : legal s) : Fin (PermutationIndex.factorial 12) :=
  ⟨PermutationIndex.rank (List.finRange 12) (List.ofFn (edgeName s hs)), by
    have h := PermutationIndex.rank_bound _ _
      (PermutationIndex.ofFn_perm (edgeName s hs) (edgeName_injective s hs))
    simpa only [List.length_finRange] using h⟩

theorem edgeRank_eq {s t : State} (hs : legal s) (ht : legal t)
    (h : edgeRank s hs = edgeRank t ht) : ∀ i, LegalEdges.row s i = LegalEdges.row t i := by
  have hv := congrArg (fun q : Fin (PermutationIndex.factorial 12) => q.val) h
  simp only [edgeRank] at hv
  have he := PermutationIndex.rank_injective _ _ _
    (PermutationIndex.ofFn_perm (edgeName s hs) (edgeName_injective s hs))
    (PermutationIndex.ofFn_perm (edgeName t ht) (edgeName_injective t ht)) hv
  intro i
  have hi := congrArg (fun l : List (Fin 12) => l[i.val]?) he
  simp only [List.getElem?_ofFn, dif_pos i.isLt, Option.some.injEq] at hi
  have hv' := congrArg (fun q : Fin 12 => q.val) hi
  change LegalEdges.row s i - 24 = LegalEdges.row t i - 24 at hv'
  have h1 := (LegalEdges.legal_range hs i).1
  have h2 := (LegalEdges.legal_range ht i).1
  omega

noncomputable def cornerRank (s : State) (hs : legal s) : Fin 11520 :=
  Classical.choose (LegalCornerIndex.legal_index hs)

theorem cornerRank_spec (s : State) (hs : legal s) :
    sameCorners s (corner (cornerRank s hs)) :=
  Classical.choose_spec (LegalCornerIndex.legal_index hs)

noncomputable def coordinates (x : Position) :
    Fin (PermutationIndex.factorial 12) × Fin 369600 × Fin 369600 × Fin 11520 :=
  (edgeRank x.val x.property, paletteRank x.val x.property false,
   paletteRank x.val x.property true, cornerRank x.val x.property)

private theorem sites_cover : ∀ i : Site, i.val < 24 ∨
    (∃ j : Fin 12, LegalEdges.site j = i) ∨
    i ∈ nativeSites false ∨ i ∈ nativeSites true := by decide +kernel

theorem coordinates_injective : Function.Injective coordinates := by
  intro x y h
  simp only [coordinates, Prod.mk.injEq] at h
  have he := edgeRank_eq x.property y.property h.1
  have ha := paletteRank_injective x.property y.property false h.2.1
  have hb := paletteRank_injective x.property y.property true h.2.2.1
  have hc : cornerRank x.val x.property = cornerRank y.val y.property := h.2.2.2
  apply Subtype.ext
  funext i
  rcases sites_cover i with hi | ⟨j, hj⟩ | hi | hi
  · have hx := cornerRank_spec x.val x.property i hi
    have hy := cornerRank_spec y.val y.property i hi
    rw [hc] at hx
    exact hx.trans hy.symm
  · subst i
    exact he j
  · exact ha i hi
  · exact hb i hi

abbrev Coordinate := Fin (PermutationIndex.factorial 12) × Fin 369600 × Fin 369600 × Fin 11520

noncomputable def representative (k : Coordinate) : State := by
  classical
  exact if h : ∃ x : Position, coordinates x = k then (Classical.choose h).val else solved

theorem representative_coordinates (x : Position) : representative (coordinates x) = x.val := by
  classical
  have h : ∃ y : Position, coordinates y = coordinates x := ⟨x, rfl⟩
  unfold representative
  rw [dif_pos h]
  have e : Classical.choose h = x := coordinates_injective (Classical.choose_spec h)
  exact congrArg Subtype.val e

/-- Every occupied coordinate suffices for the fixed-frame upper bound.
Unused Cartesian coordinates need no certificates. -/
theorem upper_of_coordinates
    (checked : ∀ k : Coordinate, (∃ x : Position, coordinates x = k) →
      within (representative k) 23) : upper 23 := by
  intro s hs
  let x : Position := ⟨s,hs⟩
  have h := checked (coordinates x) ⟨x,rfl⟩
  rwa [representative_coordinates] at h

#print axioms coordinates_injective
#print axioms upper_of_coordinates
end Fto.Lower.LegalCoordinates
