import Fto.Sliced
namespace Fto.Sliced.Construct23Round108Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round108Start : Rows
  | 0 => 0x05020000
  | 1 => 0x03040403
  | 2 => 0x00010201
  | 3 => 0x06070604
  | 4 => 0x02050202
  | 5 => 0x07070707
  | 6 => 0x05010505
  | 7 => 0x06030606
  | 8 => 0x03030403
  | 9 => 0x01000105
  | 10 => 0x04060707
  | 11 => 0x00050201
  | 12 => 0x07040406
  | 13 => 0x01000005
  | 14 => 0x03030303
  | 15 => 0x05010100
  | 16 => 0x00000100
  | 17 => 0x04040304
  | 18 => 0x02020502
  | 19 => 0x06060706
  | 20 => 0x02050502
  | 21 => 0x04060304
  | 22 => 0x01020001
  | 23 => 0x07070607
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1c1c1c1c
  | 29 => 0x1e1e1e1e
  | 30 => 0x22222222
  | 31 => 0x23232323
  | 32 => 0x20202020
  | 33 => 0x21212121
  | 34 => 0x1f1f1f1f
  | 35 => 0x1d1d1d1d
  | 36 => 0x24242424
  | 37 => 0x29292929
  | 38 => 0x29292929
  | 39 => 0x24242424
  | 40 => 0x25252525
  | 41 => 0x24242424
  | 42 => 0x26262626
  | 43 => 0x26262626
  | 44 => 0x26262626
  | 45 => 0x2a2a2a2a
  | 46 => 0x28282828
  | 47 => 0x2b2b2b2b
  | 48 => 0x2b2b2b2b
  | 49 => 0x2a2a2a2a
  | 50 => 0x27272727
  | 51 => 0x29292929
  | 52 => 0x25252525
  | 53 => 0x25252525
  | 54 => 0x27272727
  | 55 => 0x28282828
  | 56 => 0x2a2a2a2a
  | 57 => 0x2b2b2b2b
  | 58 => 0x27272727
  | 59 => 0x28282828
  | _ => 0
def round108 : Batch := ⟨4, round108Start,
  0x00000000, [
  0x080d0d0d,
  0x06090809,
  0x0d020f01,
  0x0e010202,
  0x0c0e0901,
  0x0a070a0a,
  0x01030d09,
  0x05020006,
  0x02000104,
  0x050a0703,
  0x09050a09,
  0x04080f06,
  0x000d0502,
  0x0b0b0700,
  0x010f0b0a,
  0x05060901,
  0x0a0b0208,
  0x0105000e,
  0x08010d0b,
  0x010a080c,
  0x0001010e,
  0x020d050b,
  0xff01ffff]⟩
theorem round108Checked : good round108 = true := by decide +kernel
theorem count : round108.count = 4 := by decide +kernel
theorem within23 (i : Fin round108.count) : within (lane round108.start i.val) 23 := by
  have h := round108Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round108 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round108Gaps
#print axioms Fto.Sliced.Construct23Round108Gaps.within23
