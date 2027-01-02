import Fto.Sliced
namespace Fto.Sliced.Construct23Round128Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round128Start : Rows
  | 0 => 0x02010100
  | 1 => 0x04070703
  | 2 => 0x01020201
  | 3 => 0x07040404
  | 4 => 0x02020000
  | 5 => 0x07070304
  | 6 => 0x05050102
  | 7 => 0x06060406
  | 8 => 0x03030404
  | 9 => 0x05050201
  | 10 => 0x07070607
  | 11 => 0x01010002
  | 12 => 0x04040606
  | 13 => 0x00000205
  | 14 => 0x03030703
  | 15 => 0x01010500
  | 16 => 0x00000102
  | 17 => 0x04040307
  | 18 => 0x02020505
  | 19 => 0x06060706
  | 20 => 0x05000001
  | 21 => 0x03060603
  | 22 => 0x00050505
  | 23 => 0x06030307
  | 24 => 0x18181818
  | 25 => 0x1a1a1a1a
  | 26 => 0x21212121
  | 27 => 0x1e1e1e1e
  | 28 => 0x19191919
  | 29 => 0x1c1c1c1c
  | 30 => 0x1f1f1f1f
  | 31 => 0x1b1b1b1b
  | 32 => 0x20202020
  | 33 => 0x23232323
  | 34 => 0x1d1d1d1d
  | 35 => 0x22222222
  | 36 => 0x26262626
  | 37 => 0x26262626
  | 38 => 0x29292929
  | 39 => 0x24242424
  | 40 => 0x24242424
  | 41 => 0x24242424
  | 42 => 0x25252525
  | 43 => 0x26262626
  | 44 => 0x25252525
  | 45 => 0x2a2a2a2a
  | 46 => 0x28282828
  | 47 => 0x2b2b2b2b
  | 48 => 0x27272727
  | 49 => 0x2b2b2b2b
  | 50 => 0x28282828
  | 51 => 0x25252525
  | 52 => 0x29292929
  | 53 => 0x29292929
  | 54 => 0x27272727
  | 55 => 0x28282828
  | 56 => 0x2a2a2a2a
  | 57 => 0x2b2b2b2b
  | 58 => 0x27272727
  | 59 => 0x2a2a2a2a
  | _ => 0
def round128 : Batch := ⟨4, round128Start,
  0x08080808, [
  0x06060606,
  0x04040f03,
  0x0f0d030c,
  0x03080f0f,
  0x0d050d0a,
  0x080f0008,
  0x0a02010a,
  0x05090508,
  0x0000080a,
  0x020a0907,
  0x0b010708,
  0x07070b04,
  0x0c0c070b,
  0x06060606,
  0x0d080100,
  0x020d0205,
  0x05020002,
  0x08090a00,
  0x0508050d,
  0x080d0200,
  0x0109ff01,
  0xffffff05,
  0xffffff00]⟩
theorem round128Checked : good round128 = true := by decide +kernel
theorem count : round128.count = 4 := by decide +kernel
theorem within23 (i : Fin round128.count) : within (lane round128.start i.val) 23 := by
  have h := round128Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round128 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round128Gaps
#print axioms Fto.Sliced.Construct23Round128Gaps.within23
