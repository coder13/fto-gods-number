import Fto.Sliced
namespace Fto.Sliced.Construct23Round163Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round163Start : Rows
  | 0 => 0x010000
  | 1 => 0x030404
  | 2 => 0x050202
  | 3 => 0x070606
  | 4 => 0x050501
  | 5 => 0x060607
  | 6 => 0x020202
  | 7 => 0x070704
  | 8 => 0x060606
  | 9 => 0x050505
  | 10 => 0x030303
  | 11 => 0x000000
  | 12 => 0x040307
  | 13 => 0x010105
  | 14 => 0x070406
  | 15 => 0x020002
  | 16 => 0x010101
  | 17 => 0x040704
  | 18 => 0x000200
  | 19 => 0x030403
  | 20 => 0x000101
  | 21 => 0x040303
  | 22 => 0x020505
  | 23 => 0x060707
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1c1c1c
  | 29 => 0x1e1e1e
  | 30 => 0x222222
  | 31 => 0x1d1d1d
  | 32 => 0x202020
  | 33 => 0x212121
  | 34 => 0x232323
  | 35 => 0x1f1f1f
  | 36 => 0x262626
  | 37 => 0x252525
  | 38 => 0x292929
  | 39 => 0x242424
  | 40 => 0x262626
  | 41 => 0x252525
  | 42 => 0x242424
  | 43 => 0x252525
  | 44 => 0x262626
  | 45 => 0x2b2b2b
  | 46 => 0x2b2b2b
  | 47 => 0x272727
  | 48 => 0x282828
  | 49 => 0x282828
  | 50 => 0x282828
  | 51 => 0x292929
  | 52 => 0x292929
  | 53 => 0x242424
  | 54 => 0x2a2a2a
  | 55 => 0x272727
  | 56 => 0x272727
  | 57 => 0x2a2a2a
  | 58 => 0x2b2b2b
  | 59 => 0x2a2a2a
  | _ => 0
def round163 : Batch := ⟨3, round163Start,
  0x000000, [
  0x0d0d0d,
  0x0e010e,
  0x000602,
  0x020005,
  0x050509,
  0x0b0303,
  0x04070c,
  0x0e0303,
  0x0c040f,
  0x030303,
  0x060f04,
  0x0d0d07,
  0x0a0c01,
  0x08080d,
  0x0b090a,
  0x040c03,
  0x030b0c,
  0x0f0e07,
  0x0c0306,
  0x070e04,
  0x030406,
  0x06030f,
  0xff060e]⟩
theorem round163Checked : good round163 = true := by decide +kernel
theorem count : round163.count = 3 := by decide +kernel
theorem within23 (i : Fin round163.count) : within (lane round163.start i.val) 23 := by
  have h := round163Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round163 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round163Gaps
#print axioms Fto.Sliced.Construct23Round163Gaps.within23
