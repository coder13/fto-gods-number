import Fto.Sliced
namespace Fto.Sliced.Construct23Round98Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round98Start : Rows
  | 0 => 0x05050100
  | 1 => 0x03030303
  | 2 => 0x00000501
  | 3 => 0x06060704
  | 4 => 0x05020505
  | 5 => 0x06060606
  | 6 => 0x02000202
  | 7 => 0x07040707
  | 8 => 0x04040407
  | 9 => 0x01010101
  | 10 => 0x07070703
  | 11 => 0x02020205
  | 12 => 0x03070307
  | 13 => 0x05050002
  | 14 => 0x07060604
  | 15 => 0x01020501
  | 16 => 0x00000205
  | 17 => 0x03030603
  | 18 => 0x01010000
  | 19 => 0x04040406
  | 20 => 0x00010100
  | 21 => 0x04030404
  | 22 => 0x02050002
  | 23 => 0x06070306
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
  | 37 => 0x25252525
  | 38 => 0x25252525
  | 39 => 0x29292929
  | 40 => 0x24242424
  | 41 => 0x29292929
  | 42 => 0x26262626
  | 43 => 0x29292929
  | 44 => 0x25252525
  | 45 => 0x2b2b2b2b
  | 46 => 0x28282828
  | 47 => 0x2a2a2a2a
  | 48 => 0x2b2b2b2b
  | 49 => 0x2a2a2a2a
  | 50 => 0x27272727
  | 51 => 0x26262626
  | 52 => 0x24242424
  | 53 => 0x26262626
  | 54 => 0x27272727
  | 55 => 0x28282828
  | 56 => 0x2b2b2b2b
  | 57 => 0x2a2a2a2a
  | 58 => 0x28282828
  | 59 => 0x27272727
  | _ => 0
def round98 : Batch := ⟨4, round98Start,
  0x00000000, [
  0x060f0607,
  0x0d0b0305,
  0x0c070204,
  0x000e0d01,
  0x0d0c0a08,
  0x09010802,
  0x0d0a050d,
  0x010d0000,
  0x08090b0a,
  0x04050e09,
  0x0e020f0c,
  0x0f040307,
  0x03060803,
  0x0d0f0d09,
  0x020b080d,
  0x00080908,
  0x02050502,
  0x09000900,
  0x02020801,
  0x050d090a,
  0x0801ff05,
  0x010affff,
  0xff09ffff]⟩
theorem round98Checked : good round98 = true := by decide +kernel
theorem count : round98.count = 4 := by decide +kernel
theorem within23 (i : Fin round98.count) : within (lane round98.start i.val) 23 := by
  have h := round98Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round98 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round98Gaps
#print axioms Fto.Sliced.Construct23Round98Gaps.within23
