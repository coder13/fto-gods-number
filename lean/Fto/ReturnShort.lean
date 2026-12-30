import Fto.CompletedKeys
import Fto.ReturnShortList

namespace Fto.Physical.KeyBatch.ReturnShort
open Algebra Coverage
set_option maxHeartbeats 20000000
set_option maxRecDepth 4096

def entries := pages.flatMap Page.entries

theorem length : entries.length = 79725 := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [entries,List.length_flatMap]
  simp only [len]
  exact count

theorem distinctKeys : entries.Nodup := by
  apply distinct
  · decide +kernel
  · decide +kernel

theorem everyShift {x : Entry} (h : x ∈ entries) (a : Block) :
    within (run (keyState x.1 x.2) (turns a)) 22 := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact p.sound (List.all_eq_true.mp checked p hp) i a

theorem required {x : Entry} (h : x ∈ entries) : Family.required .eleven x.1 = true := by
  have req : pages.all (fun p => Family.required .eleven p.ring) = true := by decide +kernel
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact List.all_eq_true.mp req p hp

def Outside := ∀ k, Family.required .eleven k = true →
  ∀ b, balanced b → (k,b) ∉ Union.keys → (k,b) ∉ entries → ∀ a : Block,
    within (run (keyState k b) (turns a)) 22

theorem reduce32 (entrances : Family.Missing .eleven) (rest : Outside)
    (long : Family.Long .eleven) : upper 32 := by
  apply Family.joined32 .eleven entrances _ long
  intro k hk b hb a
  by_cases h : (k,b) ∈ Union.keys
  · exact Union.allShifts h a
  by_cases r : (k,b) ∈ entries
  · exact everyShift r a
  exact rest k hk b hb h r a

end Fto.Physical.KeyBatch.ReturnShort
