import Fto.ThirteenBase
import Fto.ThirteenMerge
import Fto.ReturnComplete

namespace Fto.Physical.KeyBatch.Thirteen
open Algebra Sliced Coverage

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

/-- Keys with a checked anchor at distance at most thirteen. -/
def reached := ReturnUnion.reached ++ pages.flatMap Page.entries

theorem throughThirteen : reached.Nodup := by
  have h := nodup
  simp only [sources,List.flatMap_append] at h
  simpa only [reached,ReturnUnion.reached,ReturnUnion.earlier,Union.keys,
    KeyBatch.entries,Sparse.entries,ReturnShort.entries,List.append_assoc] using h

theorem pageSize : (pages.flatMap Page.entries).length = 1176863 := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [List.length_flatMap]
  simp only [len,count]

theorem reachedSize : reached.length = 2893661 := by
  rw [reached,List.length_append,ReturnUnion.reachedSize,pageSize]

theorem pageLabels : ∀ p ∈ pages, Family.required .eleven p.ring = true := by
  have h : pages.all (fun p => Family.required .eleven p.ring) = true := by
    decide +kernel
  exact List.all_eq_true.mp h

private theorem previousShort (x : Entry) (hx : x ∈ ReturnUnion.reached) :
    shortKey x :=
  ⟨ReturnUnion.reachedLabels hx,colourBalance (x := x) (ReturnUnion.listedShifts x hx)⟩

theorem reachedShort {x : Entry} (hx : x ∈ reached) : shortKey x := by
  rcases List.mem_append.mp hx with h | h
  · exact previousShort x h
  exact shortEntries Thirteen.checked pageLabels h

theorem census : ∃ xs : List Entry, xs.length = 2893661 ∧ xs.Nodup ∧
    ∀ x ∈ xs, shortKey x :=
  ⟨reached,reachedSize,throughThirteen,fun _ => reachedShort⟩

theorem remainingBound (ys : List Entry) (nd : ys.Nodup)
    (outside : ∀ y ∈ ys, shortKey y ∧ y ∉ reached) : ys.length ≤ 1171939 := by
  have h := exceptionBound previousShort Thirteen.checked pageLabels throughThirteen ys nd (by
    intro y hy
    have ⟨short,miss⟩ := outside y hy
    exact ⟨short,fun h => miss (List.mem_append_left _ h),
      fun h => miss (List.mem_append_right _ h)⟩)
  rwa [pageSize] at h

/-- The remaining shifts at each thirteen-turn anchor. -/
def Tails : Prop :=
  ∀ p ∈ pages, ∀ i : Fin p.count, ∀ u ∈ Thin9.tails,
    ∀ t, Multi.AtShift (Sparse.reference p i) u t → within t 22

def Remaining : Prop := ∀ x : Entry, shortKey x → x ∉ reached → solves x

theorem listedShifts (tails : Tails) : ∀ x ∈ reached, solves x := by
  intro x hx
  rcases List.mem_append.mp hx with h | h
  · exact ReturnUnion.listedShifts x h
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  intro a
  apply Classical.byContradiction
  intro bad
  obtain ⟨u,hu,shift⟩ := anyTail (List.all_eq_true.mp Thirteen.checked p hp) i a bad
  exact bad (tails p hp i u hu _ shift)

theorem closeShort (tails : Tails) (rest : Remaining) : Family.Short .eleven := by
  intro k hk b hb
  change solves (k,b)
  rcases Classical.em ((k,b) ∈ reached) with h | h
  · exact listedShifts tails (k,b) h
  exact rest (k,b) ⟨hk,hb⟩ h

theorem complete32 (entrance : Family.OneEntrance) (tails : Tails)
    (rest : Remaining) (long : Family.Long .eleven) : upper 32 :=
  Family.one32 entrance (closeShort tails rest) long

end Fto.Physical.KeyBatch.Thirteen
