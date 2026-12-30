import Fto.Reduced32
import Fto.Extended23.E01
import Fto.Extended23.E02
import Fto.Extended23.E03
import Fto.Extended23.E04
import Fto.Extended23.E05
import Fto.Extended23.E06
import Fto.Extended23.E07
import Fto.Extended23.E08
import Fto.Extended23.E09
import Fto.Extended23.E10
import Fto.Extended23.E11

namespace Fto.Physical.KeyBatch.Extended23
open Combined ProductGraph SingleSide

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

def certs := part01 ++ part02 ++ part03 ++ part04 ++ part05 ++ part06 ++
    part07 ++ part08 ++ part09 ++ part10 ++ part11

theorem sub : (reached certs).Sublist Thirteen.reached := included rfl

theorem size : (reached certs).length = 1971920 := by
  rw [reached,List.length_append,ReturnUnion.reachedSize,Combined.length]
  simp only [certs,List.map_append,List.sum_append,part01Count,part02Count,part03Count,
    part04Count,part05Count,part06Count,part07Count,part08Count,part09Count,
    part10Count,part11Count]

theorem census : ∃ xs : List Entry, xs.length = 1971920 ∧ xs.Nodup ∧
    ∀ x ∈ xs, shortKey x ∧ LongFamily.solves23 x :=
  ⟨_,size,sub.nodup Thirteen.throughThirteen,
    fun x h => ⟨Thirteen.reachedShort (sub.subset h),done certs x h⟩⟩

theorem outstanding (ys : List Entry) (nd : ys.Nodup)
    (pending : ∀ y ∈ ys, y ∈ Thirteen.reached ∧ y ∉ reached certs) :
    ys.length * Shell.tails.length ≤ 29495712 := by
  have h := tailBound sub ys nd pending
  rw [size] at h
  rw [Shell.tail_size]
  omega

theorem finish32 (d : Slot → Fin 11) (next : Downhill d)
    (tails : Tail23.Tails (reached certs)) (rest : Tail23.Remaining (reached certs))
    (long : NonzeroKeys.Remaining)
    (ten : ∀ q, (ProductGraph.budget d q).val = 10 → q ∉ rareSlots →
      Fibre32 ((concrete d).rep q)) : upper 32 :=
  Finish26.reduced32 d next (done certs) tails rest long ten

end Fto.Physical.KeyBatch.Extended23
