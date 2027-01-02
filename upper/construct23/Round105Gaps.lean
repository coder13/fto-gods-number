import Fto.Sliced
namespace Fto.Sliced.Construct23Round105Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round105Start : Rows
  | 0 => 0x05010000
  | 1 => 0x03030403
  | 2 => 0x00050201
  | 3 => 0x06070604
  | 4 => 0x02050202
  | 5 => 0x07030707
  | 6 => 0x05000505
  | 7 => 0x06060606
  | 8 => 0x03040403
  | 9 => 0x01020105
  | 10 => 0x04060707
  | 11 => 0x00000201
  | 12 => 0x07070607
  | 13 => 0x02020502
  | 14 => 0x04040304
  | 15 => 0x01010001
  | 16 => 0x01000005
  | 17 => 0x03030303
  | 18 => 0x05010100
  | 19 => 0x07040406
  | 20 => 0x00020100
  | 21 => 0x04070304
  | 22 => 0x02050502
  | 23 => 0x06060706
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
  | 45 => 0x2a2a2a2a
  | 46 => 0x28282828
  | 47 => 0x2a2a2a2a
  | 48 => 0x2b2b2b2b
  | 49 => 0x2a2a2a2a
  | 50 => 0x27272727
  | 51 => 0x29292929
  | 52 => 0x24242424
  | 53 => 0x24242424
  | 54 => 0x27272727
  | 55 => 0x2b2b2b2b
  | 56 => 0x28282828
  | 57 => 0x2b2b2b2b
  | 58 => 0x27272727
  | 59 => 0x28282828
  | _ => 0
def round105 : Batch := ⟨4, round105Start,
  0x00000000, [
  0x0d0d0d05,
  0x00000101,
  0x080a060f,
  0x0a080a05,
  0x08070007,
  0x020e0204,
  0x000b0502,
  0x0f0a0908,
  0x0c09080d,
  0x0b020e0a,
  0x000d020d,
  0x0f010600,
  0x0a050d0c,
  0x09030e09,
  0x02060303,
  0x080f0008,
  0x01030a0d,
  0x070d0902,
  0x03080508,
  0x04020101,
  0x07080808,
  0x03050d09,
  0xff08ff0a]⟩
theorem round105Checked : good round105 = true := by decide +kernel
theorem count : round105.count = 4 := by decide +kernel
theorem within23 (i : Fin round105.count) : within (lane round105.start i.val) 23 := by
  have h := round105Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round105 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round105Gaps
#print axioms Fto.Sliced.Construct23Round105Gaps.within23
