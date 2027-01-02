import Fto.Sliced
namespace Fto.Sliced.Construct23Round171Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round171Start : Rows
  | 0 => 0x05010000
  | 1 => 0x07030404
  | 2 => 0x01050202
  | 3 => 0x03070606
  | 4 => 0x00000000
  | 5 => 0x06040603
  | 6 => 0x05020501
  | 7 => 0x03060304
  | 8 => 0x06060303
  | 9 => 0x00050505
  | 10 => 0x04030707
  | 11 => 0x02000101
  | 12 => 0x07030707
  | 13 => 0x05010505
  | 14 => 0x06040606
  | 15 => 0x02000202
  | 16 => 0x01010101
  | 17 => 0x07070407
  | 18 => 0x02020002
  | 19 => 0x04040304
  | 20 => 0x01050105
  | 21 => 0x04060703
  | 22 => 0x00020200
  | 23 => 0x03070406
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
  | 36 => 0x26262626
  | 37 => 0x24242424
  | 38 => 0x26262626
  | 39 => 0x29292929
  | 40 => 0x25252525
  | 41 => 0x29292929
  | 42 => 0x24242424
  | 43 => 0x29292929
  | 44 => 0x25252525
  | 45 => 0x27272727
  | 46 => 0x27272727
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x24242424
  | 52 => 0x25252525
  | 53 => 0x26262626
  | 54 => 0x2a2a2a2a
  | 55 => 0x2a2a2a2a
  | 56 => 0x2a2a2a2a
  | 57 => 0x2b2b2b2b
  | 58 => 0x2b2b2b2b
  | 59 => 0x2b2b2b2b
  | _ => 0
def round171 : Batch := ⟨4, round171Start,
  0x00000000, [
  0x03030303,
  0x06090906,
  0x0a080e08,
  0x080d0a0d,
  0x0d020d01,
  0x07060f0f,
  0x0c030b04,
  0x060f0f0f,
  0x040e0c03,
  0x0f0b0f0f,
  0x0e07030c,
  0x050a050b,
  0x00050409,
  0x02000205,
  0x07010100,
  0x0c0e040f,
  0x0f0b0704,
  0x0306060b,
  0x04040f0e,
  0x0b03060c,
  0x0f0c0c0e,
  0x0e0f0f03,
  0xffff0e06]⟩
theorem round171Checked : good round171 = true := by decide +kernel
theorem count : round171.count = 4 := by decide +kernel
theorem within23 (i : Fin round171.count) : within (lane round171.start i.val) 23 := by
  have h := round171Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round171 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round171Gaps
#print axioms Fto.Sliced.Construct23Round171Gaps.within23
