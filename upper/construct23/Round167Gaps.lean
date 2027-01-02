import Fto.Sliced
namespace Fto.Sliced.Construct23Round167Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round167Start : Rows
  | 0 => 0x050201
  | 1 => 0x030604
  | 2 => 0x000000
  | 3 => 0x060403
  | 4 => 0x000005
  | 5 => 0x030306
  | 6 => 0x010102
  | 7 => 0x040407
  | 8 => 0x070307
  | 9 => 0x010001
  | 10 => 0x030603
  | 11 => 0x050505
  | 12 => 0x060604
  | 13 => 0x020202
  | 14 => 0x070706
  | 15 => 0x050500
  | 16 => 0x020502
  | 17 => 0x060704
  | 18 => 0x000101
  | 19 => 0x040307
  | 20 => 0x020205
  | 21 => 0x040403
  | 22 => 0x010100
  | 23 => 0x070706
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
  | 36 => 0x242424
  | 37 => 0x292929
  | 38 => 0x242424
  | 39 => 0x252525
  | 40 => 0x292929
  | 41 => 0x292929
  | 42 => 0x262626
  | 43 => 0x252525
  | 44 => 0x262626
  | 45 => 0x272727
  | 46 => 0x272727
  | 47 => 0x272727
  | 48 => 0x282828
  | 49 => 0x282828
  | 50 => 0x282828
  | 51 => 0x242424
  | 52 => 0x262626
  | 53 => 0x252525
  | 54 => 0x2a2a2a
  | 55 => 0x2a2a2a
  | 56 => 0x2a2a2a
  | 57 => 0x2b2b2b
  | 58 => 0x2b2b2b
  | 59 => 0x2b2b2b
  | _ => 0
def round167 : Batch := ⟨3, round167Start,
  0x000000, [
  0x0b0b0b,
  0x040d0d,
  0x080c08,
  0x0a090a,
  0x050a01,
  0x0f0f04,
  0x030e06,
  0x0f0f0f,
  0x060b0c,
  0x0f0f0e,
  0x0b0607,
  0x0e0209,
  0x0d0302,
  0x020100,
  0x000505,
  0x0f030c,
  0x03070e,
  0x0e0404,
  0x0c0f03,
  0x0b0406,
  0x0c0b0b,
  0x060f0f,
  0x040cff]⟩
theorem round167Checked : good round167 = true := by decide +kernel
theorem count : round167.count = 3 := by decide +kernel
theorem within23 (i : Fin round167.count) : within (lane round167.start i.val) 23 := by
  have h := round167Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round167 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round167Gaps
#print axioms Fto.Sliced.Construct23Round167Gaps.within23
