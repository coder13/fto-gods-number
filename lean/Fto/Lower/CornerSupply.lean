import Fto.Lower.CornerLadderData
import Fto.Lower.ExitMenuPalettes
namespace Fto.Lower.CornerLadder
open LegalCoordinates ExitMenu.Fibre ExitMenu.Palettes

theorem onto {n : Nat} (f : Fin n → Fin n) (inj : Function.Injective f) (k : Fin n) :
    ∃ j, f j = k := by
  apply Classical.byContradiction
  intro none
  have fresh : k ∉ (List.finRange n).map f := by
    intro h
    obtain ⟨i,_,hi⟩ := List.mem_map.mp h
    exact none ⟨i,hi⟩
  have nd : (k :: (List.finRange n).map f).Nodup := by
    refine List.nodup_cons.mpr ⟨fresh,?_⟩
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun ne eq => ne (inj eq))
  have h := ExitMenu.Cover.lengthBound _ (List.finRange n) nd (fun {_} _ => List.mem_finRange _)
  simp at h; omega

theorem everyCorner (s : Position) (k : Fin 11520) :
    ∃ t : Position, Fto.Fibre.sameBase t.val s.val ∧
      cornerRank t.val t.property = k := by
  obtain ⟨f,inj,fixed,_⟩ := stage0 s
  let rank := fun i => cornerRank (f i).val (f i).property
  have distinct : Function.Injective rank := by
    intro i j eq
    apply inj
    apply Subtype.ext
    funext p
    by_cases h : p.val < 24
    · have a := cornerRank_spec _ (f i).property p h
      have b := cornerRank_spec _ (f j).property p h
      unfold rank at eq
      rw [eq] at a
      exact a.trans b.symm
    · exact (fixed i p (by omega)).trans (fixed j p (by omega)).symm
  obtain ⟨i,hi⟩ := onto rank distinct k
  exact ⟨f i,fixed i,hi⟩

def referenceScramble : List Move := [3,1,3,8,13,11,13,6,15,11]

theorem referenceHere : Here (run solved referenceScramble) := by
  funext i
  exact (by decide +kernel : ∀ j, LegalEdges.row (run solved referenceScramble) j = reference j) i

theorem supply : CornerSupply := by
  intro k
  let s : Position := ⟨run solved referenceScramble,⟨referenceScramble,rfl⟩⟩
  obtain ⟨t,h,r⟩ := everyCorner s k
  refine ⟨t,?_,r⟩
  unfold Here
  rw [← referenceHere]
  funext i
  exact h (LegalEdges.site i) (by unfold LegalEdges.site; simp)

theorem realized : Realized := reduce supply

theorem exactReference :
    ∃ xs : List State, xs.Nodup ∧ xs.length = 1573679923200000 ∧
      ∀ s, s ∈ xs ↔ legal s ∧ Here s :=
  ⟨targets realized,distinct realized,size realized,membership realized⟩

#print axioms everyCorner
#print axioms realized
#print axioms exactReference
end Fto.Lower.CornerLadder

namespace Fto.Lower.CornerLadder
open LegalCoordinates ExitMenu.Fibre ExitMenu.Palettes

/-- Every occupied fixed edge row admits a complete, collision-free numbering. -/
theorem exactRow (s : Position) (n : Fin 1573679923200000) :
    ∃ x : Position, LegalEdges.row x.val = LegalEdges.row s.val ∧ index (key x) = n ∧
      ∀ y : Position, LegalEdges.row y.val = LegalEdges.row s.val → index (key y) = n → x = y := by
  obtain ⟨⟨a,b,j⟩,hn⟩ : ∃ k : Key, index k = n := ⟨decodeIndex n,right n⟩
  obtain ⟨t,base,rank⟩ := everyCorner s j
  obtain ⟨x,eq,k⟩ := realize t (a,b)
  have hx : LegalEdges.row x.val = LegalEdges.row s.val := by
    funext i
    exact (eq (LegalEdges.site i) (by unfold LegalEdges.site; simp; omega)).trans
      (base (LegalEdges.site i) (by unfold LegalEdges.site; simp))
  rw [rank] at k
  have ix : index (key x) = n := (congrArg index k).trans hn
  refine ⟨x,hx,ix,?_⟩
  intro y hy iy
  have same := congrArg decodeIndex (ix.trans iy.symm)
  rw [left,left] at same
  apply coordinates_injective
  refine Prod.ext ?_ same
  have er : edgeName x.val x.property = edgeName y.val y.property := by
    funext i
    apply Fin.ext
    have h := congrFun (hx.trans hy.symm) i
    simp only [edgeName, h]
  change edgeRank x.val x.property = edgeRank y.val y.property
  unfold edgeRank
  simp only [er]

#print axioms exactRow
end Fto.Lower.CornerLadder
