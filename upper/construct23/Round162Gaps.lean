import Fto.Sliced
namespace Fto.Sliced.Construct23Round162Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round162Start : Rows
  | 0 => 0x01010100
  | 1 => 0x03030304
  | 2 => 0x05050502
  | 3 => 0x07070706
  | 4 => 0x02020100
  | 5 => 0x07070403
  | 6 => 0x05050001
  | 7 => 0x06060304
  | 8 => 0x07040706
  | 9 => 0x02020202
  | 10 => 0x04060407
  | 11 => 0x01000105
  | 12 => 0x06030303
  | 13 => 0x00000000
  | 14 => 0x04060606
  | 15 => 0x02050505
  | 16 => 0x00000502
  | 17 => 0x03030604
  | 18 => 0x01010201
  | 19 => 0x04040707
  | 20 => 0x00010001
  | 21 => 0x06070403
  | 22 => 0x05020205
  | 23 => 0x03040607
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
  | 36 => 0x26262626
  | 37 => 0x24242424
  | 38 => 0x29292929
  | 39 => 0x29292929
  | 40 => 0x25252525
  | 41 => 0x25252525
  | 42 => 0x24242424
  | 43 => 0x26262626
  | 44 => 0x29292929
  | 45 => 0x2b2b2b2b
  | 46 => 0x2b2b2b2b
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x26262626
  | 52 => 0x24242424
  | 53 => 0x25252525
  | 54 => 0x2a2a2a2a
  | 55 => 0x27272727
  | 56 => 0x27272727
  | 57 => 0x2a2a2a2a
  | 58 => 0x2b2b2b2b
  | 59 => 0x2a2a2a2a
  | _ => 0
def round162 : Batch := ⟨4, round162Start,
  0x00000000, [
  0x0d0d0d0d,
  0x000f0f00,
  0x07020502,
  0x05010201,
  0x0108010d,
  0x03030b0f,
  0x040e060c,
  0x03030f03,
  0x060c0e07,
  0x03030304,
  0x0c06070b,
  0x09040905,
  0x0e000a09,
  0x0d090d0a,
  0x080a0b08,
  0x0e030607,
  0x0b0e0304,
  0x0f040c0f,
  0x03070e0e,
  0x0f06040c,
  0x06070306,
  0x030c0703,
  0x070fffff]⟩
theorem round162Checked : good round162 = true := by decide +kernel
theorem count : round162.count = 4 := by decide +kernel
theorem within23 (i : Fin round162.count) : within (lane round162.start i.val) 23 := by
  have h := round162Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round162 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round162Gaps
#print axioms Fto.Sliced.Construct23Round162Gaps.within23
