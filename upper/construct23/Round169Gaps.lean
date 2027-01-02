import Fto.Sliced
namespace Fto.Sliced.Construct23Round169Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round169Start : Rows
  | 0 => 0x010000
  | 1 => 0x030404
  | 2 => 0x050202
  | 3 => 0x070606
  | 4 => 0x050101
  | 5 => 0x060404
  | 6 => 0x020000
  | 7 => 0x070303
  | 8 => 0x030604
  | 9 => 0x010501
  | 10 => 0x040307
  | 11 => 0x000002
  | 12 => 0x070303
  | 13 => 0x020505
  | 14 => 0x040707
  | 15 => 0x010101
  | 16 => 0x000105
  | 17 => 0x040706
  | 18 => 0x020202
  | 19 => 0x060407
  | 20 => 0x000200
  | 21 => 0x060706
  | 22 => 0x050505
  | 23 => 0x030603
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1e1e1e
  | 29 => 0x1f1f1f
  | 30 => 0x202020
  | 31 => 0x232323
  | 32 => 0x1c1c1c
  | 33 => 0x212121
  | 34 => 0x222222
  | 35 => 0x1d1d1d
  | 36 => 0x262626
  | 37 => 0x252525
  | 38 => 0x292929
  | 39 => 0x262626
  | 40 => 0x242424
  | 41 => 0x242424
  | 42 => 0x242424
  | 43 => 0x252525
  | 44 => 0x252525
  | 45 => 0x272727
  | 46 => 0x272727
  | 47 => 0x272727
  | 48 => 0x282828
  | 49 => 0x282828
  | 50 => 0x282828
  | 51 => 0x292929
  | 52 => 0x292929
  | 53 => 0x262626
  | 54 => 0x2a2a2a
  | 55 => 0x2a2a2a
  | 56 => 0x2a2a2a
  | 57 => 0x2b2b2b
  | 58 => 0x2b2b2b
  | 59 => 0x2b2b2b
  | _ => 0
def round169 : Batch := ⟨3, round169Start,
  0x000000, [
  0x0f0f0f,
  0x0d0d04,
  0x0a0c0a,
  0x090809,
  0x000905,
  0x040b0b,
  0x070f06,
  0x0b0b0b,
  0x0c0e07,
  0x0f0b0b,
  0x03070e,
  0x08010f,
  0x01060d,
  0x020001,
  0x050502,
  0x0c060b,
  0x0f0306,
  0x04040f,
  0x060b0c,
  0x07040e,
  0x0e0e0c,
  0x0b0b07,
  0xff0c04]⟩
theorem round169Checked : good round169 = true := by decide +kernel
theorem count : round169.count = 3 := by decide +kernel
theorem within23 (i : Fin round169.count) : within (lane round169.start i.val) 23 := by
  have h := round169Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round169 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round169Gaps
#print axioms Fto.Sliced.Construct23Round169Gaps.within23
