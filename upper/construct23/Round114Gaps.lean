import Fto.Sliced
namespace Fto.Sliced.Construct23Round114Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round114Start : Rows
  | 0 => 0x010101
  | 1 => 0x070403
  | 2 => 0x020005
  | 3 => 0x040307
  | 4 => 0x010101
  | 5 => 0x030704
  | 6 => 0x050200
  | 7 => 0x070403
  | 8 => 0x060306
  | 9 => 0x020002
  | 10 => 0x070607
  | 11 => 0x050505
  | 12 => 0x030604
  | 13 => 0x010201
  | 14 => 0x040707
  | 15 => 0x000502
  | 16 => 0x000100
  | 17 => 0x060306
  | 18 => 0x050505
  | 19 => 0x030703
  | 20 => 0x000000
  | 21 => 0x040404
  | 22 => 0x020202
  | 23 => 0x060606
  | 24 => 0x181818
  | 25 => 0x1a1a1a
  | 26 => 0x222222
  | 27 => 0x1b1b1b
  | 28 => 0x212121
  | 29 => 0x1d1d1d
  | 30 => 0x1e1e1e
  | 31 => 0x1c1c1c
  | 32 => 0x202020
  | 33 => 0x1f1f1f
  | 34 => 0x191919
  | 35 => 0x232323
  | 36 => 0x242424
  | 37 => 0x292929
  | 38 => 0x262626
  | 39 => 0x262626
  | 40 => 0x292929
  | 41 => 0x242424
  | 42 => 0x252525
  | 43 => 0x252525
  | 44 => 0x242424
  | 45 => 0x2b2b2b
  | 46 => 0x272727
  | 47 => 0x2b2b2b
  | 48 => 0x282828
  | 49 => 0x272727
  | 50 => 0x272727
  | 51 => 0x262626
  | 52 => 0x252525
  | 53 => 0x292929
  | 54 => 0x2a2a2a
  | 55 => 0x2a2a2a
  | 56 => 0x2a2a2a
  | 57 => 0x282828
  | 58 => 0x282828
  | 59 => 0x2b2b2b
  | _ => 0
def round114 : Batch := ⟨3, round114Start,
  0x000000, [
  0x0e0e0e,
  0x0c0707,
  0x030e0f,
  0x040f0e,
  0x0b000f,
  0x080d06,
  0x0a0907,
  0x050e08,
  0x070c0a,
  0x0c0609,
  0x0e0b07,
  0x0f0408,
  0x04030e,
  0x01010c,
  0x0b0506,
  0x06080f,
  0x030104,
  0x090b00,
  0x0d0f01,
  0x020602,
  0x000f00,
  0x010301,
  0xff0fff]⟩
theorem round114Checked : good round114 = true := by decide +kernel
theorem count : round114.count = 3 := by decide +kernel
theorem within23 (i : Fin round114.count) : within (lane round114.start i.val) 23 := by
  have h := round114Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round114 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round114Gaps
#print axioms Fto.Sliced.Construct23Round114Gaps.within23
