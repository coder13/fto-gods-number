import Fto.Sliced
namespace Fto.Sliced.Construct23Round161Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round161Start : Rows
  | 0 => 0x02020202
  | 1 => 0x07060604
  | 2 => 0x05000001
  | 3 => 0x06040407
  | 4 => 0x01010102
  | 5 => 0x04040407
  | 6 => 0x00000005
  | 7 => 0x03030306
  | 8 => 0x04060403
  | 9 => 0x01050100
  | 10 => 0x07030706
  | 11 => 0x02000205
  | 12 => 0x06040604
  | 13 => 0x05010502
  | 14 => 0x03070306
  | 15 => 0x00020000
  | 16 => 0x00050500
  | 17 => 0x04060703
  | 18 => 0x02020101
  | 19 => 0x06070304
  | 20 => 0x05050505
  | 21 => 0x07070607
  | 22 => 0x01010201
  | 23 => 0x03030703
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1c1c1c1c
  | 29 => 0x1e1e1e1e
  | 30 => 0x22222222
  | 31 => 0x1d1d1d1d
  | 32 => 0x20202020
  | 33 => 0x21212121
  | 34 => 0x23232323
  | 35 => 0x1f1f1f1f
  | 36 => 0x24242424
  | 37 => 0x24242424
  | 38 => 0x25252525
  | 39 => 0x24242424
  | 40 => 0x26262626
  | 41 => 0x29292929
  | 42 => 0x26262626
  | 43 => 0x25252525
  | 44 => 0x29292929
  | 45 => 0x2b2b2b2b
  | 46 => 0x2b2b2b2b
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x26262626
  | 52 => 0x29292929
  | 53 => 0x25252525
  | 54 => 0x2a2a2a2a
  | 55 => 0x27272727
  | 56 => 0x27272727
  | 57 => 0x2a2a2a2a
  | 58 => 0x2b2b2b2b
  | 59 => 0x2a2a2a2a
  | _ => 0
def round161 : Batch := ⟨4, round161Start,
  0x00000000, [
  0x0c0d0402,
  0x0d0c0100,
  0x02010009,
  0x0002030c,
  0x0d00060e,
  0x030b0303,
  0x0f070704,
  0x030c0306,
  0x0e0f0e0b,
  0x03030801,
  0x07040f08,
  0x0608090a,
  0x050a0d0d,
  0x08090f04,
  0x0a0b0b06,
  0x03070c0c,
  0x0f03030f,
  0x060e0c0e,
  0x040f0707,
  0x07060303,
  0x040304ff,
  0x0e04ffff,
  0x0cffffff]⟩
theorem round161Checked : good round161 = true := by decide +kernel
theorem count : round161.count = 4 := by decide +kernel
theorem within23 (i : Fin round161.count) : within (lane round161.start i.val) 23 := by
  have h := round161Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round161 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round161Gaps
#print axioms Fto.Sliced.Construct23Round161Gaps.within23
