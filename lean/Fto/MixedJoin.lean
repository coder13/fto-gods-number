import Fto.ExtendedFinish
import Fto.ThirteenClosure

namespace Fto.Physical.KeyBatch.MixedJoin
open Algebra Sliced Coverage NonzeroKeys MixedCensus ExtendedFinish

set_option maxRecDepth 8192
set_option maxHeartbeats 3000000

variable {s t : List Cert} {ps : List Page} {a b : Nat}

/-- The selected lanes already include the initial pairs. Append them only
to the earlier return census, so no overlapping alternate is counted twice. -/
theorem shortSolved (sub : (MixedCensus.entries s).Sublist (Thirteen.pages.flatMap Page.entries))
    (len : (MixedCensus.entries s).length = a) :
    ∃ xs : List Entry, xs.length = 1716798 + a ∧ xs.Nodup ∧
      ∀ x ∈ xs, shortKey x ∧ LongFamily.solves23 x := by
  have inc : (ReturnUnion.reached ++ MixedCensus.entries s).Sublist Thirteen.reached :=
    sub.append_left _
  refine ⟨ReturnUnion.reached ++ MixedCensus.entries s, by rw [List.length_append, ReturnUnion.reachedSize, len],
    inc.nodup Thirteen.throughThirteen, ?_⟩
  intro x hx
  refine ⟨Thirteen.reachedShort (inc.subset hx), ?_⟩
  rcases List.mem_append.mp hx with h | h
  · exact fun z => weaken (ReturnUnion.listedShifts x h z) (by decide)
  exact MixedCensus.solved s x h

/-- Instantiate with Long13.checked, PairedCensus.labels, Long13.unionNodup
and the two generated Subset and Size theorem pairs. -/
theorem allSolved (ok : ps.all (fun p => p.goodAt 13) = true)
    (labels : ∀ p ∈ ps, Family.required .fifteen p.ring = true)
    (nd : (known ++ ps.flatMap Page.entries).Nodup)
    (ss : (MixedCensus.entries s).Sublist (Thirteen.pages.flatMap Page.entries))
    (sl : (MixedCensus.entries s).length = a)
    (ts : (MixedCensus.entries t).Sublist (ps.flatMap Page.entries))
    (tl : (MixedCensus.entries t).length = b) :
    ∃ xs : List Entry, xs.length = 3344852 + (a + b) ∧ xs.Nodup ∧
      ∀ x ∈ xs, (shortKey x ∨ longKey x) ∧ LongFamily.solves23 x := by
  rw [show 3344852 + (a + b) = (1716798 + a) + (1628054 + b) by omega]
  exact NonzeroCensus.join (shortSolved ss sl)
    (NonzeroCensus.long ok labels nd ts (MixedCensus.solved t) tl)

/-- Bound exceptional shifts on the two 13-turn catalogues only. -/
theorem allTails (nd : (known ++ ps.flatMap Page.entries).Nodup)
    (size : (ps.flatMap Page.entries).length = 1549938)
    (aligned : s.map Cert.dst = Thirteen.pages) (sl : (MixedCensus.entries s).length = a)
    (ts : (MixedCensus.entries t).Sublist (ps.flatMap Page.entries)) (tl : (MixedCensus.entries t).length = b)
    (xs ys : List Entry) (nx : xs.Nodup) (ny : ys.Nodup)
    (left : ∀ x ∈ xs, x ∈ Thirteen.pages.flatMap Page.entries ∧ x ∉ MixedCensus.entries s)
    (right : ∀ y ∈ ys, y ∈ ps.flatMap Page.entries ∧ y ∉ MixedCensus.entries t) :
    (xs.length + ys.length) * Shell.tails.length ≤
      ((1176863 - a) + (1549938 - b)) * 32 := by
  let layer : Layer := ⟨Thirteen.pages, Thirteen.checked, s, aligned⟩
  have h : xs.length * Shell.tails.length ≤
      ((Thirteen.pages.flatMap Page.entries).length - (MixedCensus.entries s).length) * 32 :=
    layer.bounds (by
      have uniq := Thirteen.throughThirteen
      unfold Thirteen.reached at uniq
      exact (List.nodup_append.mp uniq).2.1) xs nx left
  have k := LongTail.tailBound nd ts ys ny right
  rw [Thirteen.pageSize, sl] at h
  rw [size, tl] at k
  rw [Nat.add_mul, Nat.add_mul]
  exact Nat.add_le_add h k

end Fto.Physical.KeyBatch.MixedJoin
