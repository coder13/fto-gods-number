import Fto.NonzeroCensus
import Fto.LongMerge
import Fto.ShortPaired
import Fto.ClippedRanks

namespace Fto.Physical.KeyBatch.PairedCensus
open Long13 NonzeroKeys ProductGraph SingleSide Projection
set_option maxRecDepth 16384
set_option maxHeartbeats 32000000

def paired := LongPaired.entries Long13.duos

theorem labels : ∀ p ∈ Long13.pages, Family.required .fifteen p.ring = true := by
  apply List.all_eq_true.mp
  decide +kernel

theorem longSolved : ∃ xs : List Entry, xs.length = 2584761 ∧ xs.Nodup ∧
    ∀ x ∈ xs, longKey x ∧ LongFamily.solves23 x :=
  NonzeroCensus.long Long13.checked labels Long13.unionNodup Long13.subset Long13.solved Long13.paired

theorem allSolved : ∃ xs : List Entry, xs.length = 5069751 ∧ xs.Nodup ∧
    ∀ x ∈ xs, (shortKey x ∨ longKey x) ∧ LongFamily.solves23 x :=
  NonzeroCensus.join ShortPaired.census longSolved

theorem outside (ys : List Entry) (nd : ys.Nodup)
    (fresh : ∀ y ∈ ys, longKey y ∧ y ∉ LongTail.reached Long13.pages) :
    ys.length ≤ 2366008 := by
  have h := LongTail.remainingBound Long13.checked labels Long13.unionNodup ys nd fresh
  rw [Long13.size] at h
  exact h

theorem tails (ys : List Entry) (nd : ys.Nodup)
    (pending : ∀ y ∈ ys, y ∈ Long13.pages.flatMap Page.entries ∧ y ∉ paired) :
    ys.length * Shell.tails.length ≤ 18983392 := by
  have h := LongTail.tailBound Long13.unionNodup Long13.subset ys nd pending
  rw [Long13.size,Long13.paired] at h
  exact h

theorem allTails (xs ys : List Entry) (nx : xs.Nodup) (ny : ys.Nodup)
    (short : ∀ x ∈ xs, x ∈ Thirteen.pages.flatMap Page.entries ∧ x ∉ ShortPaired.paired)
    (long : ∀ y ∈ ys, y ∈ Long13.pages.flatMap Page.entries ∧ y ∉ paired) :
    (xs.length + ys.length) * Shell.tails.length ≤ 32060864 := by
  rw [Nat.add_mul]
  exact Nat.add_le_add (ShortPaired.tailBound xs nx short) (tails ys ny long)

theorem finish {p : BitDownhill.Table} (l : BitDownhill.large p)
    {w : C → Move → BitDownhill.Network}
    (v : ∀ c m, BitDownhill.Verified c m (w c m))
    (ok : ∀ c, BitDownhill.scan p w c = true)
    (shortTails : ShortPaired.Tails) (shortRest : ShortPaired.Remaining)
    (longTails : LongTail.Tails Long13.pages paired) (longRest : LongTail.Remaining Long13.pages)
    (deep : ∀ q, 10 ≤ BitDownhill.rank p q → q ∉ rareSlots →
      Fibre32 ((concrete (BitDownhill.clipped p)).rep q)) : upper 32 :=
  BitDownhill.finish l v ok (Finish26.base ⟨ShortPaired.close shortTails shortRest,
    LongTail.close Long13.checked Long13.solved longTails longRest⟩) deep

end Fto.Physical.KeyBatch.PairedCensus
