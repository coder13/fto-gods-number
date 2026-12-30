import Fto.MergeList
import Fto.MergeProof
import Fto.TripleFinishes

namespace Fto.Physical.KeyBatch.Union
open Algebra Coverage
set_option maxHeartbeats 6000000

/-- The two source lists cannot overlap. Any duplicate would make the
sorted output too large to be a subset of their union. -/
theorem disjoint : ∀ x ∈ KeyBatch.entries, x ∉ Sparse.entries :=
  Merge.disjoint checked sorted count

def keys := KeyBatch.entries ++ Sparse.entries

theorem nodup : keys.Nodup := by
  refine List.nodup_append.mpr ⟨noDuplicates,Sparse.noDuplicates,?_⟩
  intro x hx y hy h
  exact disjoint x hx (h.symm ▸ hy)

theorem size : keys.length = 1183784 := by
  rw [keys,List.length_append,entryCount,Sparse.entryCount]

theorem shifts (rest : Sparse.LastLanes) {x : Entry} (hx : x ∈ keys) (a : Block) :
    within (run (keyState x.1 x.2) (turns a)) 22 := by
  rcases List.mem_append.mp hx with h | h
  · exact allShifts (member h) a
  · obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
    exact Sparse.listedShifts rest ⟨p,hp,i,rfl,rfl⟩ a

theorem labels {x : Entry} (hx : x ∈ keys) : Family.required .eleven x.1 = true := by
  rcases List.mem_append.mp hx with h | h
  · exact (validKey h).1
  · obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
    have req : Sparse.pages.all (fun p => Family.required .eleven p.ring) = true := by decide +kernel
    exact List.all_eq_true.mp req p hp

private theorem baseFramed {s : State} {n : Nat} (h : within s n) : framed s := by
  obtain ⟨w,hl,r,hr⟩ := h
  have back : framed (run s w) := ⟨r,[],hr.symm⟩
  clear hr hl
  induction w generalizing s with
  | nil => exact back
  | cons m w ih =>
    have h := framed_run (ih (s := step s m) back) [inverse m]
    change framed (step (step s m) (inverse m)) at h
    rwa [undo_step] at h

theorem balance (rest : Sparse.LastLanes) {x : Entry} (hx : x ∈ keys) : balanced x.2 := by
  have bal := balancedB (baseFramed (s := keyState x.1 x.2) (shifts rest hx []))
  have recover : bColours (keyState x.1 x.2) = x.2 := by
    funext j
    have read : ∀ j : Tip, let q := tipSite 2 j
        ¬q.val < 24 ∧ Projection.centre true q ∧
        Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48) = j := by decide +kernel
    simp only [bColours,Function.comp_apply,keyState,(read j).1,(read j).2.1,
      (read j).2.2,↓reduceIte]
  rwa [recover] at bal

end Fto.Physical.KeyBatch.Union
