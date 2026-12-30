import Fto.Merge
import Fto.SparseFinishes

namespace Fto.Physical.KeyBatch
open Coverage Algebra

namespace Merge

def list (xs : List Merge) := (xs.map Merge.out).flatMap Page.entries

variable {xs : List Merge}

theorem listSize (xs : List Merge) : (list xs).length = (xs.map Merge.n).sum := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [list,List.length_flatMap]
  simp only [List.map_map,Function.comp_def,len]
  rfl

theorem unique (hc : xs.all Merge.ok = true)
    (hs : xs.Pairwise fun m u => m.separate u = true) : (list xs).Nodup := by
  have good := List.all_eq_true.mp hc
  apply distinct
  · apply List.all_eq_true.mpr
    intro p hp
    obtain ⟨m,hm,rfl⟩ := List.mem_map.mp hp
    exact order (good m hm)
  · apply List.pairwise_map.mpr
    apply hs.imp_of_mem
    intro m u hm hu sep
    rw [Page.prior,(edges (good m hm)).2,(edges (good u hu)).1]
    exact sep

theorem origin (hc : xs.all Merge.ok = true) {x} (h : x ∈ list xs) :
    x ∈ entries ∨ x ∈ Sparse.entries := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨m,hm,rfl⟩ := List.mem_map.mp hp
  exact source (List.all_eq_true.mp hc m hm) he

private theorem noCommon {α} (us vs ws : List α) (nodup : ws.Nodup)
    (size : ws.length = us.length + vs.length)
    (included : ∀ x ∈ ws, x ∈ us ∨ x ∈ vs) (x : α) (h : x ∈ us) (bad : x ∈ vs) : False := by
  classical
  have sub : ws ⊆ us.erase x ++ vs := by
    intro y hy
    apply List.mem_append.mpr
    by_cases he : y = x
    · exact Or.inr (he.symm ▸ bad)
    exact (included y hy).imp_left (List.mem_erase_of_ne he).mpr
  have small := nodup.length_le_of_subset sub
  rw [List.length_append,List.length_erase_of_mem h] at small
  have pos := List.length_pos_of_mem h
  omega

theorem disjoint (hc : xs.all Merge.ok = true)
    (hs : xs.Pairwise fun m u => m.separate u = true)
    (n : (xs.map Merge.n).sum = 1183784) :
    ∀ x ∈ entries, x ∉ Sparse.entries := by
  apply noCommon entries Sparse.entries (list xs) (unique hc hs)
  · rw [listSize,n,entryCount,Sparse.entryCount]
  exact fun _ h => origin hc h

end Merge
end Fto.Physical.KeyBatch
