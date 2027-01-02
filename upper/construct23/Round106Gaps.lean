import Fto.Sliced
namespace Fto.Sliced.Construct23Round106Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round106Start : Rows
  | 0 => 0x05010000
  | 1 => 0x07040604
  | 2 => 0x01000502
  | 3 => 0x03030306
  | 4 => 0x00000502
  | 5 => 0x04060707
  | 6 => 0x02050105
  | 7 => 0x06030306
  | 8 => 0x04040404
  | 9 => 0x00010101
  | 10 => 0x03070707
  | 11 => 0x01020202
  | 12 => 0x07070704
  | 13 => 0x05050500
  | 14 => 0x06060603
  | 15 => 0x02020201
  | 16 => 0x01020201
  | 17 => 0x07060603
  | 18 => 0x02000005
  | 19 => 0x04040407
  | 20 => 0x05010005
  | 21 => 0x03030303
  | 22 => 0x00050100
  | 23 => 0x06070406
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
  | 45 => 0x27272727
  | 46 => 0x2a2a2a2a
  | 47 => 0x2a2a2a2a
  | 48 => 0x27272727
  | 49 => 0x2b2b2b2b
  | 50 => 0x2a2a2a2a
  | 51 => 0x29292929
  | 52 => 0x25252525
  | 53 => 0x25252525
  | 54 => 0x2b2b2b2b
  | 55 => 0x2b2b2b2b
  | 56 => 0x28282828
  | 57 => 0x28282828
  | 58 => 0x28282828
  | 59 => 0x27272727
  | _ => 0
def round106 : Batch := ⟨4, round106Start,
  0x00000000, [
  0x0d050905,
  0x08020d0c,
  0x020c0102,
  0x000e0708,
  0x0f00060a,
  0x04010c09,
  0x03000805,
  0x02020500,
  0x05000204,
  0x0a09000a,
  0x010a0d0c,
  0x0d060b01,
  0x09050104,
  0x0b040a0b,
  0x0c0b0908,
  0x07020302,
  0x0b050405,
  0x01020e09,
  0x00090f0d,
  0x0a050b00,
  0x0001ff01,
  0x0905ffff,
  0x00ffffff]⟩
theorem round106Checked : good round106 = true := by decide +kernel
theorem count : round106.count = 4 := by decide +kernel
theorem within23 (i : Fin round106.count) : within (lane round106.start i.val) 23 := by
  have h := round106Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round106 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round106Gaps
#print axioms Fto.Sliced.Construct23Round106Gaps.within23
