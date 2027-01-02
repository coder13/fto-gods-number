import Fto.Lower.EdgePopulation
namespace Fto.Lower.EdgeLadder
open LegalEdges LegalCoordinates ExitMenu.Fibre

abbrev Catalogue := Fin 239500800 × Fin 1573679923200000

theorem census : ∃ f : Catalogue → Position, Function.Injective f ∧
    ∀ s : Position, ∃ i, f i = s := by
  obtain ⟨bank,distinct,_⟩ := stage0 ⟨solved,⟨[],rfl⟩⟩
  let rank := fun i => number (bank i)
  have inj : Function.Injective rank := fun _ _ h => distinct (equalRow h)
  let g := fun i : Catalogue => CornerLadder.exactRow (bank i.1) i.2
  let f := fun i => Classical.choose (g i)
  have h := fun i => Classical.choose_spec (g i)
  refine ⟨f,?_,?_⟩
  · intro i j eq
    exact Prod.ext (distinct ((h i).1.symm.trans
      ((congrArg (fun x : Position => row x.val) eq).trans (h j).1)))
      ((h i).2.1.symm.trans ((congrArg (fun x => index (key x)) eq).trans (h j).2.1))
  · intro s
    obtain ⟨i,hi⟩ := CornerLadder.onto rank inj (number s)
    exact ⟨(i,index (key s)),(h _).2.2 s (equalRow hi.symm) rfl⟩
#print axioms census
end Fto.Lower.EdgeLadder

namespace Fto.Lower.EdgeLadder
open LegalCoordinates

abbrev Index := Fin 376897600550338560000000

def splitIndex (i : Index) : Catalogue :=
  (⟨i.val / 1573679923200000,by omega⟩, ⟨i.val % 1573679923200000,by omega⟩)

def joinIndex (p : Catalogue) : Index :=
  ⟨p.1.val * 1573679923200000 + p.2.val,by omega⟩

theorem unjoin (p : Catalogue) : splitIndex (joinIndex p) = p := by
  apply Prod.ext <;> apply Fin.ext <;> simp only [splitIndex,joinIndex] <;> omega

theorem unsplit (i : Index) : joinIndex (splitIndex i) = i := by
  apply Fin.ext
  simp only [splitIndex,joinIndex]
  omega

noncomputable def entry (i : Index) : Position := Classical.choose census (splitIndex i)

theorem exactPopulation : Function.Injective entry ∧ ∀ s : Position, ∃ i, entry i = s := by
  obtain ⟨inj,all⟩ := Classical.choose_spec census
  constructor
  · intro i j eq
    exact (unsplit i).symm.trans ((congrArg joinIndex (inj eq)).trans (unsplit j))
  · intro s
    obtain ⟨p,hp⟩ := all s
    exact ⟨joinIndex p,by unfold entry; rw [unjoin,hp]⟩

theorem exactCoverage : upper 23 ↔ ∀ i : Index, within (entry i).val 23 := by
  constructor
  · exact fun h i => h _ (entry i).property
  · intro h s hs
    obtain ⟨i,hi⟩ := exactPopulation.2 ⟨s,hs⟩
    have hw := h i
    rwa [hi] at hw

#print axioms exactPopulation
#print axioms exactCoverage
end Fto.Lower.EdgeLadder
