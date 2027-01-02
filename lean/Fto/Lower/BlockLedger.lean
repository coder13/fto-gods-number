import Fto.Lower.BlockRelabel
namespace Fto.Lower.BlockRelabel
open LegalCoordinates BlockLadder RegionMass
open GlobalCheckerOrbit (block blockSymm)
open PinnedSymmetry (change)

def insert (x : Position) (xs : List Position) :=
  if xs.any (fun y => matchesBlock x.val y.val) then xs else x::xs

def reduce : List Position → List Position
  | [] => []
  | x::xs => insert x (reduce xs)

theorem reduceSpec (xs : List Position) : (reduce xs).Pairwise apart ∧
    reduce xs ⊆ xs ∧ ∀ n, unionOf (reduce xs) n ↔ unionOf xs n := by
  induction xs with
  | nil => exact ⟨by simp [reduce],fun _ h => h,fun _ => Iff.rfl⟩
  | cons x xs ih =>
    obtain ⟨d,sub,c⟩ := ih
    rw [reduce,insert]
    split
    · rename_i h
      obtain ⟨t,ht,g⟩ := List.any_eq_true.mp h
      have b := (matches_iff x t).mp g
      refine ⟨d,fun _ h => List.mem_cons_of_mem _ (sub h),?_⟩
      intro n
      constructor
      · rintro ⟨s,hs,r⟩
        exact ⟨s,List.mem_cons_of_mem _ (sub hs),r⟩
      · rintro ⟨s,hs,r⟩
        rcases List.mem_cons.mp hs with rfl|k
        · exact ⟨t,ht,same (blockSymm b) _ r⟩
        · exact (c n).mpr ⟨s,k,r⟩
    · rename_i miss
      refine ⟨List.pairwise_cons.mpr ⟨?_,d⟩,List.cons_subset_cons _ sub,?_⟩
      · intro t ht b
        exact miss (List.any_eq_true.mpr ⟨t,ht,(matches_iff x t).mpr b⟩)
      · intro n
        have cons (l : List Position) : unionOf (x::l) n ↔ region x n ∨ unionOf l n := by
          constructor
          · rintro ⟨s,hs,r⟩
            rcases List.mem_cons.mp hs with rfl|k
            · exact Or.inl r
            · exact Or.inr ⟨s,k,r⟩
          · rintro (r|⟨s,k,r⟩)
            · exact ⟨x,by simp,r⟩
            · exact ⟨s,List.mem_cons_of_mem _ k,r⟩
        rw [cons,cons,c]

def images (xs : List Position) := xs.flatMap (fun s => indices.map (change s))
def count (xs : List Position) := (reduce (images xs)).length

theorem certificate {xs : List Position} {k} (ok : ∀ s ∈ xs, Sound (region s) k) :
    HasMass (unionOf (images xs)) (count xs * 933120) ∧ Sound (unionOf (images xs)) k := by
  obtain ⟨d,_,e⟩ := reduceSpec (images xs)
  obtain ⟨l,nd,len,g⟩ := account d
  refine ⟨⟨l,nd,len,fun n => (g n).trans (e n)⟩,solvedUnion ?_⟩
  intro t ht
  obtain ⟨s,hs,h⟩ := List.mem_flatMap.mp ht
  obtain ⟨c,hc,rfl⟩ := List.mem_map.mp h
  exact shift (ok s hs) c hc

#print axioms certificate
end Fto.Lower.BlockRelabel
