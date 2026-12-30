import Fto.KeyList
import Fto.KeyOrder
import Fto.FamilyJoined

namespace Fto.Physical.KeyBatch
open Coverage Algebra

/-- A page contains the opposite centres before the initial A shift.
One record supplies solutions for arbitrary shifts of this same key. -/
def Listed (k : RingId) (b : Colours) : Prop :=
  ∃ p ∈ pages, ∃ i : Fin p.count, p.ring = k ∧ p.key i = b

theorem allShifts {k : RingId} {b : Colours} (h : Listed k b) (a : Block) :
    within (run (keyState k b) (turns a)) 22 := by
  obtain ⟨p,hp,i,rfl,rfl⟩ := h
  exact p.sound (List.all_eq_true.mp checked p hp) i a

set_option maxHeartbeats 300000000
set_option maxRecDepth 8192

def entries := pages.flatMap Page.entries

theorem entryCount : entries.length = 607578 := by
  rw [entries,List.length_flatMap]
  have h : ∀ p : Page, p.entries.length = p.count := by
    intro p
    simp [Page.entries]
  simp only [h]
  exact count

theorem noDuplicates : entries.Nodup := by
  apply distinct
  · decide +kernel
  · decide +kernel

theorem member {x : Entry} (h : x ∈ entries) : Listed x.1 x.2 := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact ⟨p,hp,i,rfl,rfl⟩

private theorem frameOfSolution {s : State} {n : Nat} (h : within s n) : framed s := by
  obtain ⟨w,hl,r,hr⟩ := h
  have back : framed (run s w) := ⟨r,[],hr.symm⟩
  clear hr hl
  induction w generalizing s with
  | nil => exact back
  | cons m w ih =>
    have h := framed_run (ih (s := step s m) back) [inverse m]
    change framed (step (step s m) (inverse m)) at h
    rwa [undo_step] at h

theorem validKey {x : Entry} (h : x ∈ entries) :
    Family.required .eleven x.1 = true ∧ balanced x.2 := by
  have h' := member h
  constructor
  · have req : pages.all (fun p => Family.required .eleven p.ring) = true := by decide +kernel
    obtain ⟨p,hp,_,he,_⟩ := h'
    rw [← he]
    exact List.all_eq_true.mp req _ hp
  · have bal := balancedB (frameOfSolution (s := keyState x.1 x.2) (allShifts h' []))
    have recover : bColours (keyState x.1 x.2) = x.2 := by
      funext j
      have read : ∀ j : Tip, let q := tipSite 2 j
          ¬q.val < 24 ∧ Projection.centre true q ∧
          Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48) = j := by decide +kernel
      simp only [bColours,Function.comp_apply,keyState,(read j).1,(read j).2.1,
        (read j).2.2,↓reduceIte]
    rwa [recover] at bal

theorem census : ∃ xs : List Entry, xs.length = 607578 ∧ xs.Nodup ∧
    ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧
      ∀ a : Block, within (run (keyState x.1 x.2) (turns a)) 22 :=
  ⟨entries,entryCount,noDuplicates,fun _ h =>
    ⟨(validKey h).1,(validKey h).2,allShifts (member h)⟩⟩

def Remaining := ∀ k, Family.required .eleven k = true →
  ∀ b, balanced b → ¬ Listed k b → ∀ a : Block,
    within (run (keyState k b) (turns a)) 22

theorem finish (r : Remaining) : Family.Short .eleven := by
  intro k h b hb a
  by_cases listed : Listed k b
  · exact allShifts listed a
  · exact r k h b hb listed a

theorem native32 (h : Family.Missing .eleven) (r : Remaining)
    (long : Family.Long .eleven) : upper 32 :=
  Family.joined32 .eleven h (finish r) long

end Fto.Physical.KeyBatch
