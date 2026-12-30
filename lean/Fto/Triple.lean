import Fto.SelectTips
import Fto.TipMatch
import Fto.AllOrbit13

namespace Fto.Physical.KeyBatch.Triple
open Sliced Algebra Coverage Relative13

def ok (t : Triple) : Bool := t.alt.goodAt 13 && t.matchesAt sym rep

theorem allShifts {t : Triple} (h : t.ok = true) (ht : t.first.ok = true)
    (hp : t.main.goodAt 12 = true) (i : Fin t.main.count)
    (hit : byte t.marked i.val ≠ 0) (w : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns w)) 22 := by
  by_cases old : byte t.first.marked i.val = 0
  · obtain ⟨hq,hmatch⟩ := Bool.and_eq_true_iff.mp h
    obtain ⟨good,rel⟩ := lookupOK (t.ix i.val) (t.rot i.val) (t.swapped i.val) (t.flipped i.val)
    exact finishMatch t.main t.alt rfl rfl hp hq i (sym (t.rot i.val)) (rep (t.ix i.val))
      (t.swapped i.val) (t.flipped i.val) _ good (symOnto _) (repOnto _) rel
      (matchAt i.isLt hmatch hit old) w
  exact Twin.allShifts ht hp i old w

end Fto.Physical.KeyBatch.Triple
