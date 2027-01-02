import Fto.Lower.BlockExpandedExample

namespace Fto.Lower.BlockRelabel
open LegalCoordinates LegalEdges BlockLadder
open RegionMass (HasMass Region)

theorem signatureRow {s t : State} (h : row s = row t) : signature s = signature t := by
  have one : ∀ i : Site, 24 ≤ i.val → i.val < 36 → s i = t i := by
    intro i lo hi
    have e : site (atEdge i) = i := by
      apply Fin.ext
      simp only [site,atEdge,Fin.val_ofNat]
      omega
    simpa only [row,e] using congrFun h (atEdge i)
  unfold signature triple
  repeat first | rw [one _ (by decide) (by decide)] | rfl

theorem sameSignature {s t : Position} (h : RelatedEdge s t) :
    signature s.val = signature t.val := by
  obtain ⟨u,e,b⟩ := h
  exact (signatureRow e.symm).trans (preserved b).symm

def panel (xs : List Position) : Region := fun x => ∃ s ∈ xs, stripe s x

theorem panelMass (xs : List Position) (h : (fingerprints xs).Nodup) :
    HasMass (panel xs) (xs.length * 127468073779200000) := by
  induction xs with
  | nil => exact ⟨[],by simp,by simp,by simp [panel]⟩
  | cons a xs ih =>
    obtain ⟨fresh,d⟩ := List.nodup_cons.mp h
    have sep : ∀ x, stripe a x → panel xs x → False := by
      rintro x ha ⟨t,ht,g⟩
      have e := sameSignature ((stripeOverlap a t).mp ⟨x,ha,g⟩)
      exact fresh (List.mem_map.mpr ⟨t,ht,e.symm⟩)
    obtain ⟨l,nd,len,m⟩ := RegionMass.disjoint (stripeMass a) (ih d) sep
    refine ⟨l,nd,by rw [len,List.length_cons,Nat.succ_mul,Nat.add_comm],?_⟩
    intro x
    rw [m]
    constructor
    · rintro (p|⟨s,hs,q⟩)
      · exact ⟨a,by simp,p⟩
      · exact ⟨s,List.mem_cons_of_mem _ hs,q⟩
    · rintro ⟨s,hs,q⟩
      rcases List.mem_cons.mp hs with rfl|v
      · exact Or.inl q
      · exact Or.inr ⟨s,v,q⟩

theorem examplePanel : HasMass (panel (images inputs)) 6118467541401600000 :=
  panelMass _ independent

#print axioms examplePanel
end Fto.Lower.BlockRelabel

namespace Fto.Lower.BlockRelabel
open LegalCoordinates BlockLadder
open RegionMass (HasMass Region domain)

theorem imagesLength (xs : List Position) : (images xs).length = xs.length*24 := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    change ((indices.map (PinnedSymmetry.change a)) ++ images xs).length = _
    rw [List.length_append,List.length_map,ih,List.length_cons,Nat.succ_mul,Nat.add_comm]
    rfl

theorem panelBound (xs : List Position) :
    ∃ m, HasMass (panel xs) m ∧ m ≤ xs.length * 127468073779200000 := by
  classical
  induction xs with
  | nil => exact ⟨0,panelMass [] (by simp [fingerprints]),by simp⟩
  | cons a xs ih =>
    obtain ⟨m,⟨l,nd,hl,mem⟩,le⟩ := ih
    let overlap := l.filter (fun x => decide (stripe a x))
    have h : HasMass (fun x => panel xs x ∧ stripe a x) overlap.length := by
      have q := List.filter_append_perm (fun x => decide (stripe a x)) l
      exact ⟨overlap,(List.nodup_append.mp (q.symm.nodup_iff.mp nd)).1,rfl,by simp [overlap,mem]⟩
    obtain ⟨r,d,len,g⟩ := RegionMass.union (show HasMass (panel xs) m from ⟨_,nd,hl,mem⟩)
      (stripeMass a) h
    refine ⟨_,⟨r,d,len,?_⟩,by rw [List.length_cons,Nat.succ_mul]; omega⟩
    intro x
    rw [g]
    constructor
    · rintro (⟨s,hs,q⟩|p)
      · exact ⟨s,List.mem_cons_of_mem _ hs,q⟩
      · exact ⟨a,by simp,p⟩
    · rintro ⟨s,hs,q⟩
      rcases List.mem_cons.mp hs with rfl|v
      · exact Or.inr q
      · exact Or.inl ⟨s,v,q⟩

theorem requiredPanels (xs : List Position) (h : ∀ x, domain x → panel (images xs) x) :
    10267 ≤ xs.length := by
  obtain ⟨m,q,le⟩ := panelBound (images xs)
  have lo := RegionMass.monotone RegionMass.population q h
  rw [imagesLength] at le
  unfold RegionMass.total at lo
  omega

theorem requiredBlocks (xs : List Position) (h : ∀ x, domain x → unionOf (images xs) x) :
    1402469376000000 ≤ xs.length := by
  obtain ⟨d,_,eq⟩ := reduceSpec (images xs)
  have lo := RegionMass.monotone RegionMass.population (account d)
    (fun x hx => (eq x).mpr (h x hx))
  have bound (l : List Position) : (reduce l).length ≤ l.length := by
    induction l with
    | nil => exact Nat.le_refl _
    | cons a l ih =>
      rw [reduce,insert,List.length_cons]
      split
      · omega
      · rw [List.length_cons]; omega
  have le := bound (images xs)
  rw [imagesLength] at le
  unfold RegionMass.total at lo
  omega

#print axioms requiredPanels
#print axioms requiredBlocks
end Fto.Lower.BlockRelabel
