import Fto.ReturnCount
import Fto.ReturnMerge
import Fto.RemainingBound

namespace Fto.Physical.KeyBatch.ReturnUnion
open Algebra Sliced Coverage

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

def reached := earlier ++ ReturnTwelve.pages.flatMap Page.entries

theorem throughTwelve : reached.Nodup := by
  have h := nodup
  simp only [sources,List.flatMap_append] at h
  simpa only [reached,earlier,Union.keys,KeyBatch.entries,Sparse.entries,ReturnShort.entries,
    List.append_assoc] using h

theorem reachedSize : reached.length = 1716798 := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [reached,earlier,List.length_append,List.length_append,Union.size,ReturnShort.length,
    List.length_flatMap]
  simp only [len,ReturnTwelve.count]

theorem firstShifts {x : Entry} (h : x ∈ earlier) : solves x := by
  rcases List.mem_append.mp h with h | h
  · exact Union.allShifts h
  exact ReturnShort.everyShift h

theorem firstCensus : ∃ xs : List Entry, xs.length = 1263509 ∧ xs.Nodup ∧
    ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧ solves x := by
  refine ⟨earlier,?_,(List.nodup_append.mp throughTwelve).1,?_⟩
  · rw [earlier,List.length_append,Union.size,ReturnShort.length]
  intro x hx
  refine ⟨?_,colourBalance (x := x) (firstShifts hx),firstShifts hx⟩
  rcases List.mem_append.mp hx with h | h
  · exact Union.labels h
  exact ReturnShort.required h

theorem firstBound (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 2802091 :=
  remainderBound firstCensus ys nd bad

/-- Every reached key has at most 32 specified exceptional shifts.
The reference is allowed to depend on the key but not on the shift. -/
theorem primaryCoverage {x : Entry} (hx : x ∈ reached) :
    ∃ v : Block, ∀ a : Block, Shell.isTail (back v ++ a) ∨
      within (run (keyState x.1 x.2) (turns a)) 22 := by
  rcases List.mem_append.mp hx with h | h
  · exact ⟨[],fun a => Or.inr (firstShifts h a)⟩
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact p.sparse (List.all_eq_true.mp ReturnTwelve.checked p hp) i

end Fto.Physical.KeyBatch.ReturnUnion
