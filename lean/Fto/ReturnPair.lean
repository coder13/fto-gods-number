import Fto.Triple

namespace Fto.Physical.KeyBatch.Triple
open Sliced Algebra Coverage Relative13

/-- With a single alternate word the first mask is empty. There is
no need to verify a second twelve-turn solution on any lane. -/
def direct (t : Triple) := (t.first.marked == 0) && t.ok

theorem directShift {t : Triple} (h : t.direct = true)
    (hp : t.main.goodAt 12 = true) (i : Fin t.main.count)
    (hit : byte t.marked i.val ≠ 0) (w : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns w)) 22 := by
  obtain ⟨none,h⟩ := Bool.and_eq_true_iff.mp h
  have old : byte t.first.marked i.val = 0 := by simp [beq_iff_eq.mp none,byte]
  obtain ⟨hq,hmatch⟩ := Bool.and_eq_true_iff.mp h
  obtain ⟨good,rel⟩ := lookupOK (t.ix i.val) (t.rot i.val) (t.swapped i.val) (t.flipped i.val)
  exact finishMatch t.main t.alt rfl rfl hp hq i (sym (t.rot i.val)) (rep (t.ix i.val))
    (t.swapped i.val) (t.flipped i.val) _ good (symOnto _) (repOnto _) rel
    (matchAt i.isLt hmatch hit old) w

end Fto.Physical.KeyBatch.Triple
