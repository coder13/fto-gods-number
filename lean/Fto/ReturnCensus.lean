import Fto.ReturnBase
import Fto.ReturnPairList

namespace Fto.Physical.KeyBatch.ReturnUnion
open Algebra Sliced Coverage ReturnTwelve

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

theorem pairedKeys :
    (earlier ++ (pairs.map Triple.main).flatMap Page.entries).Nodup := by
  rw [ReturnTwelve.linked]
  exact throughTwelve

theorem newCount : (pairs.map (fun t => Sparse.markedBytes t.combined)).sum = 376974 := by
  decide +kernel

theorem outstanding :
    ((ReturnTwelve.pages.map Page.count).sum -
      (pairs.flatMap Triple.selected).length) * Shell.tails.length = 2442080 := by
  rw [List.length_flatMap,ReturnTwelve.count,Shell.tail_size]
  simp only [Triple.selectedSize,newCount]

theorem primary : (pairs.map Triple.main).all (fun p => p.goodAt 12) = true := by
  rw [ReturnTwelve.linked]
  exact ReturnTwelve.checked

theorem certificate {x : Entry} (h : x ∈ covered pairs) (a : Block) :
    within (run (keyState x.1 x.2) (turns a)) 22 :=
  allShifts valid primary h a

theorem census : ∃ xs : List Entry, xs.length = 1640483 ∧ xs.Nodup ∧
    ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2 ∧
      ∀ a : Block, within (run (keyState x.1 x.2) (turns a)) 22 := by
  refine ⟨covered pairs, ?_, distinctCovered pairedKeys, ?_⟩
  · rw [sizeOfCovered,newCount]
  · intro x hx
    have good : (pairs.map Triple.main).all
        (fun p => Family.required .eleven p.ring) = true := by
      rw [ReturnTwelve.linked]
      decide +kernel
    exact ⟨labels good hx,colourBalance (x := x) (certificate hx),certificate hx⟩

theorem exceptionBound (ys : List Entry) (nd : ys.Nodup)
    (bad : ∀ y ∈ ys, shortKey y ∧ ¬solves y) : ys.length ≤ 2425117 :=
  remainderBound (n := 1640483) census ys nd bad

theorem reduce32 (entrances : Family.Missing .eleven)
    (tail : Unmarked pairs) (outside : Outside pairs)
    (long : Family.Long .eleven) : upper 32 :=
  Family.joined32 .eleven entrances (finish valid primary tail outside) long

end Fto.Physical.KeyBatch.ReturnUnion
