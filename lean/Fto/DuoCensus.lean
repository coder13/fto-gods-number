import Fto.NineComplete
import Fto.DuoCensus.R01
import Fto.DuoCensus.R02
import Fto.DuoCensus.R03
import Fto.DuoCensus.R04
import Fto.DuoCensus.R05
import Fto.DuoCensus.R06
import Fto.DuoCensus.R07
import Fto.DuoCensus.R08
import Fto.DuoCensus.R09
import Fto.DuoCensus.R10
import Fto.DuoCensus.R11
import Fto.TwoAnchorList
import Fto.ThirteenClosure

namespace Fto.Physical.KeyBatch.DuoCensus
open Algebra Coverage

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

def bundles : List Bundle := [R01, R02, R03, R04, R05, R06, R07, R08, R09, R10, R11]

/-- Reuse the thirteen-turn union certificate for disjointness from the
keys reached through twelve turns. -/
theorem subsetThirteen : TwoAnchor.entries ⊆ Thirteen.pages.flatMap Page.entries := by
  have sourceEq : bundles.map Bundle.source = TwoAnchor.pages := rfl
  have targetEq : bundles.flatMap Bundle.targets = Thirteen.pages := rfl
  have unique := (List.nodup_append.mp Thirteen.throughThirteen).2.1
  rw [← targetEq] at unique
  have sub := bundledSubset bundles unique
  rw [sourceEq, targetEq] at sub
  exact sub

def reached : List Entry := ReturnUnion.reached ++ TwoAnchor.entries

theorem unique : reached.Nodup := by
  obtain ⟨nd12,_,apart⟩ := List.nodup_append.mp Thirteen.throughThirteen
  exact List.nodup_append.mpr ⟨nd12,TwoAnchor.unique,
    fun x hx y hy => apart x hx y (subsetThirteen hy)⟩

theorem size : reached.length = 1758015 := by
  rw [reached, List.length_append, ReturnUnion.reachedSize, TwoAnchor.length]

theorem listedShifts (db : NineTest.Complete NineRoutes.db) {x : Entry}
    (hx : x ∈ reached) : solves x := by
  rcases List.mem_append.mp hx with h | h
  · exact ReturnUnion.listedShifts x h
  · exact TwoAnchor.covered db h

theorem census (db : NineTest.Complete NineRoutes.db) :
    ∃ xs : List Entry, xs.length = 1758015 ∧ xs.Nodup ∧
      ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧ solves x := by
  refine ⟨reached,size,unique,?_⟩
  intro x hx
  have short : shortKey x := Thirteen.reachedShort (by
    rcases List.mem_append.mp hx with h | h
    · exact List.mem_append_left _ h
    · exact List.mem_append_right _ (subsetThirteen h))
  exact ⟨short.1,short.2,listedShifts db hx⟩

theorem remainingBound (db : NineTest.Complete NineRoutes.db)
    (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 2307585 :=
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
    ∃ xs : List Entry, xs.length = 1758015 ∧ xs.Nodup ∧
      ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧ solves x :=
  census NineRoutes.checked

theorem verifiedBound (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 2307585 :=
  remainingBound NineRoutes.checked ys nd bad

theorem complete32
    (entrance : Family.OneEntrance) (rest : Remaining)
    (long : Family.Long .eleven) : upper 32 :=
  Family.one32 entrance (closeShort NineRoutes.checked rest) long

end Fto.Physical.KeyBatch.DuoCensus
