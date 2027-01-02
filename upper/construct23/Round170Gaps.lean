import Fto.Sliced
namespace Fto.Sliced.Construct23Round170Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round170Start : Rows
  | 0 => 0x02020202
  | 1 => 0x07060604
  | 2 => 0x05000001
  | 3 => 0x06040407
  | 4 => 0x00000005
  | 5 => 0x03030306
  | 6 => 0x01010102
  | 7 => 0x04040407
  | 8 => 0x03070306
  | 9 => 0x00020000
  | 10 => 0x06040604
  | 11 => 0x05010502
  | 12 => 0x04060703
  | 13 => 0x02020101
  | 14 => 0x06070304
  | 15 => 0x00050500
  | 16 => 0x02000205
  | 17 => 0x04060403
  | 18 => 0x01050100
  | 19 => 0x07030706
  | 20 => 0x05050505
  | 21 => 0x07070607
  | 22 => 0x01010201
  | 23 => 0x03030703
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1e1e1e1e
  | 29 => 0x23232323
  | 30 => 0x20202020
  | 31 => 0x1d1d1d1d
  | 32 => 0x1c1c1c1c
  | 33 => 0x21212121
  | 34 => 0x22222222
  | 35 => 0x1f1f1f1f
  | 36 => 0x24242424
  | 37 => 0x24242424
  | 38 => 0x25252525
  | 39 => 0x26262626
  | 40 => 0x29292929
  | 41 => 0x29292929
  | 42 => 0x26262626
  | 43 => 0x24242424
  | 44 => 0x26262626
  | 45 => 0x27272727
  | 46 => 0x27272727
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x29292929
  | 52 => 0x25252525
  | 53 => 0x25252525
  | 54 => 0x2a2a2a2a
  | 55 => 0x2a2a2a2a
  | 56 => 0x2a2a2a2a
  | 57 => 0x2b2b2b2b
  | 58 => 0x2b2b2b2b
  | 59 => 0x2b2b2b2b
  | _ => 0
def round170 : Batch := ⟨4, round170Start,
  0x00000000, [
  0x0f0f0f0f,
  0x0c0c0505,
  0x02010402,
  0x00020100,
  0x0d000009,
  0x030b030c,
  0x0f07060e,
  0x030c0303,
  0x0e0f0704,
  0x03030306,
  0x07040e0b,
  0x06080801,
  0x050a0f08,
  0x0809090a,
  0x0a0b0d0d,
  0x03070f04,
  0x0f030b06,
  0x060e0c0c,
  0x040f030f,
  0x07060c0e,
  0x04030707,
  0x0e040303,
  0x0cff04ff]⟩
theorem round170Checked : good round170 = true := by decide +kernel
theorem count : round170.count = 4 := by decide +kernel
theorem within23 (i : Fin round170.count) : within (lane round170.start i.val) 23 := by
  have h := round170Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round170 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round170Gaps
#print axioms Fto.Sliced.Construct23Round170Gaps.within23
