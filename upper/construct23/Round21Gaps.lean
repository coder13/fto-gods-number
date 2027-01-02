import Fto.Sliced
namespace Fto.Sliced.Construct23Round21Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round21Start : Rows
  | 0 => 0x050201
  | 1 => 0x060704
  | 2 => 0x020500
  | 3 => 0x070603
  | 4 => 0x000102
  | 5 => 0x030407
  | 6 => 0x010005
  | 7 => 0x040306
  | 8 => 0x070406
  | 9 => 0x010200
  | 10 => 0x030604
  | 11 => 0x050002
  | 12 => 0x040703
  | 13 => 0x020105
  | 14 => 0x060307
  | 15 => 0x000501
  | 16 => 0x050100
  | 17 => 0x030706
  | 18 => 0x000205
  | 19 => 0x060403
  | 20 => 0x010502
  | 21 => 0x070304
  | 22 => 0x020001
  | 23 => 0x040607
  | 24 => 0x181818
  | 25 => 0x1a1a1a
  | 26 => 0x1b1b1b
  | 27 => 0x222222
  | 28 => 0x1f1f1f
  | 29 => 0x1d1d1d
  | 30 => 0x212121
  | 31 => 0x1e1e1e
  | 32 => 0x1c1c1c
  | 33 => 0x202020
  | 34 => 0x232323
  | 35 => 0x191919
  | 36 => 0x252525
  | 37 => 0x262626
  | 38 => 0x292929
  | 39 => 0x252525
  | 40 => 0x262626
  | 41 => 0x242424
  | 42 => 0x262626
  | 43 => 0x242424
  | 44 => 0x242424
  | 45 => 0x272727
  | 46 => 0x2b2b2b
  | 47 => 0x2b2b2b
  | 48 => 0x2a2a2a
  | 49 => 0x282828
  | 50 => 0x282828
  | 51 => 0x252525
  | 52 => 0x292929
  | 53 => 0x292929
  | 54 => 0x2a2a2a
  | 55 => 0x272727
  | 56 => 0x2b2b2b
  | 57 => 0x2a2a2a
  | 58 => 0x272727
  | 59 => 0x282828
  | _ => 0
def round21 : Batch := ⟨3, round21Start,
  0x0a0006, [
  0x040e0c,
  0x0f0c03,
  0x0a0f06,
  0x070d00,
  0x010c0b,
  0x0e0809,
  0x0c0305,
  0x0e0d01,
  0x0c0402,
  0x0b0e04,
  0x010c0e,
  0x04070b,
  0x0a0c02,
  0x0e0008,
  0x050707,
  0x030109,
  0x060e07,
  0x0b0b0e,
  0x040f07,
  0x0b0e0b,
  0x07030e,
  0x030f0c,
  0x0e0b07]⟩
theorem round21Checked : good round21 = true := by decide +kernel
theorem count : round21.count = 3 := by decide +kernel
theorem within23 (i : Fin round21.count) : within (lane round21.start i.val) 23 := by
  have h := round21Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round21 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round21Gaps
#print axioms Fto.Sliced.Construct23Round21Gaps.within23
