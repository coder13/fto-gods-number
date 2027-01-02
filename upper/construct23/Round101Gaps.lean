import Fto.Sliced
namespace Fto.Sliced.Construct23Round101Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round101Start : Rows
  | 0 => 0x02010000
  | 1 => 0x07040604
  | 2 => 0x05000502
  | 3 => 0x06030306
  | 4 => 0x01000502
  | 5 => 0x04060707
  | 6 => 0x00050105
  | 7 => 0x03030306
  | 8 => 0x03040404
  | 9 => 0x05010101
  | 10 => 0x07070707
  | 11 => 0x01020202
  | 12 => 0x06070406
  | 13 => 0x05010005
  | 14 => 0x03030303
  | 15 => 0x00050100
  | 16 => 0x02050500
  | 17 => 0x04060603
  | 18 => 0x01020201
  | 19 => 0x07070704
  | 20 => 0x02020201
  | 21 => 0x06060603
  | 22 => 0x00000005
  | 23 => 0x04040407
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
  | 37 => 0x25252525
  | 38 => 0x25252525
  | 39 => 0x29292929
  | 40 => 0x25252525
  | 41 => 0x29292929
  | 42 => 0x26262626
  | 43 => 0x26262626
  | 44 => 0x26262626
  | 45 => 0x27272727
  | 46 => 0x2a2a2a2a
  | 47 => 0x28282828
  | 48 => 0x27272727
  | 49 => 0x2b2b2b2b
  | 50 => 0x2a2a2a2a
  | 51 => 0x29292929
  | 52 => 0x24242424
  | 53 => 0x24242424
  | 54 => 0x2b2b2b2b
  | 55 => 0x2a2a2a2a
  | 56 => 0x2b2b2b2b
  | 57 => 0x28282828
  | 58 => 0x28282828
  | 59 => 0x27272727
  | _ => 0
def round101 : Batch := ⟨4, round101Start,
  0x00000000, [
  0x0a020d0c,
  0x0d0d0a02,
  0x04030d03,
  0x0f070201,
  0x0b0e0508,
  0x0a0b0c0a,
  0x08000e09,
  0x02010b00,
  0x0905050b,
  0x00080c04,
  0x01090a05,
  0x030d0802,
  0x07030205,
  0x0c060d03,
  0x030f0008,
  0x090d0402,
  0x0d080300,
  0x02010605,
  0x0d050402,
  0x010a0301,
  0x0d08ff0d,
  0xff09ff09,
  0xff08ffff]⟩
theorem round101Checked : good round101 = true := by decide +kernel
theorem count : round101.count = 4 := by decide +kernel
theorem within23 (i : Fin round101.count) : within (lane round101.start i.val) 23 := by
  have h := round101Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round101 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round101Gaps
#print axioms Fto.Sliced.Construct23Round101Gaps.within23
