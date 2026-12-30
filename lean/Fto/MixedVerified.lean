import Fto.MixedShort
import Fto.MixedLong
import Fto.MixedJoin
import Fto.PairedCensus

namespace Fto.Physical.KeyBatch.MixedVerified
open NonzeroKeys MixedCensus ExtendedFinish Projection ProductGraph SingleSide
set_option maxRecDepth 16384
set_option maxHeartbeats 32000000

/-- These two checked layers replace the earlier 13+13 pair catalogue.
Do not add that count a second time. -/
def leftLayer : Layer := ⟨Thirteen.pages, Thirteen.checked, short, shortPages⟩
def rightLayer : Layer := ⟨Long13.pages, Long13.checked, long, longPages⟩

theorem allSolved : ∃ xs : List Entry, xs.length = 6023358 ∧ xs.Nodup ∧
    ∀ x ∈ xs, (shortKey x ∨ longKey x) ∧ LongFamily.solves23 x :=
  MixedJoin.allSolved Long13.checked PairedCensus.labels Long13.unionNodup
    shortSubset shortSize longSubset longSize

/-- Only the 13-turn catalogues enter this count. The missing keys outside
those catalogues are a separate obligation. -/
theorem allTails (xs ys : List Entry) (nx : xs.Nodup) (ny : ys.Nodup)
    (left : ∀ x ∈ xs, x ∈ Thirteen.pages.flatMap Page.entries ∧ x ∉ MixedCensus.entries short)
    (right : ∀ y ∈ ys, y ∈ Long13.pages.flatMap Page.entries ∧ y ∉ MixedCensus.entries long) :
    (xs.length + ys.length) * Shell.tails.length ≤ 1545440 :=
  MixedJoin.allTails Long13.unionNodup Long13.size shortPages shortSize longSubset longSize
    xs ys nx ny left right

theorem finish {p : BitDownhill.Table} (l : BitDownhill.large p)
    {w : C → Move → BitDownhill.Network}
    (v : ∀ c m, BitDownhill.Verified c m (w c m))
    (ok : ∀ c, BitDownhill.scan p w c = true)
    (f : New14)
    (left : LongTail.Tails leftLayer.pages leftLayer.full)
    (right : LongTail.Tails rightLayer.pages rightLayer.full)
    (outside : Outside leftLayer rightLayer f)
    (deep : ∀ q, 10 ≤ BitDownhill.rank p q → q ∉ rareSlots →
      Fibre32 ((concrete (BitDownhill.clipped p)).rep q)) : upper 32 :=
  ExtendedFinish.finish l v ok leftLayer rightLayer f left right outside deep

end Fto.Physical.KeyBatch.MixedVerified
