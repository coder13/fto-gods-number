import Fto.NineComplete
import Fto.Combined.B01
import Fto.Combined.B02
import Fto.Combined.B03
import Fto.Combined.B04
import Fto.Combined.B05
import Fto.Combined.B06
import Fto.Combined.B07
import Fto.Combined.B08
import Fto.Combined.B09
import Fto.Combined.B10
import Fto.Combined.B11
import Fto.ThirteenClosure

namespace Fto.Physical.KeyBatch.Combined
open Algebra Coverage

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

def certified : List Verified :=
  block01 ++ block02 ++ block03 ++ block04 ++ block05 ++ block06 ++
    block07 ++ block08 ++ block09 ++ block10 ++ block11

def added : List Entry := entries (certified.map Verified.group)

theorem addedSublist : added.Sublist (Thirteen.pages.flatMap Page.entries) := by
  have destinations : (certified.map Verified.group).map Group.dst = Thirteen.pages := rfl
  rw [← destinations]
  exact Combined.sublist (certified.map Verified.group)

theorem addedSize : added.length = 554287 := by
  rw [added, Combined.length]
  simp only [certified, List.map_append, List.sum_append, block01Count, block02Count,
    block03Count, block04Count, block05Count, block06Count, block07Count,
    block08Count, block09Count, block10Count, block11Count]

def reached : List Entry := ReturnUnion.reached ++ added

theorem unique : reached.Nodup :=
  ((List.Sublist.refl ReturnUnion.reached).append addedSublist).nodup Thirteen.throughThirteen

theorem size : reached.length = 2271085 := by
  rw [reached, List.length_append, ReturnUnion.reachedSize, addedSize]

theorem listedShifts (db : NineTest.Complete NineRoutes.db) {x : Entry}
    (hx : x ∈ reached) : solves x := by
  rcases List.mem_append.mp hx with h | h
  · exact ReturnUnion.listedShifts x h
  · exact Combined.solved db certified x h

theorem census (db : NineTest.Complete NineRoutes.db) :
    ∃ xs : List Entry, xs.length = 2271085 ∧ xs.Nodup ∧
      ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧ solves x := by
  refine ⟨reached,size,unique,?_⟩
  intro x hx
  have short : shortKey x := Thirteen.reachedShort (by
    rcases List.mem_append.mp hx with h | h
    · exact List.mem_append_left _ h
    · exact List.mem_append_right _ (addedSublist.subset h))
  exact ⟨short.1,short.2,listedShifts db hx⟩

theorem remainingBound (db : NineTest.Complete NineRoutes.db)
    (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 1794515 :=
  remainderBound (census db) ys nd bad

def Remaining : Prop := ∀ x : Entry, shortKey x → x ∉ reached → solves x

theorem closeShort (db : NineTest.Complete NineRoutes.db) (rest : Remaining) :
    Family.Short .eleven := by
  intro k hk b hb
  change solves (k,b)
  rcases Classical.em ((k,b) ∈ reached) with h | h
  · exact listedShifts db h
  · exact rest (k,b) ⟨hk,hb⟩ h

theorem verifiedCensus :
    ∃ xs : List Entry, xs.length = 2271085 ∧ xs.Nodup ∧
      ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧ solves x :=
  census NineRoutes.checked

theorem verifiedBound (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 1794515 :=
  remainingBound NineRoutes.checked ys nd bad

theorem complete32
    (entrance : Family.OneEntrance) (rest : Remaining)
    (long : Family.Long .eleven) : upper 32 :=
  Family.one32 entrance (closeShort NineRoutes.checked rest) long

end Fto.Physical.KeyBatch.Combined
