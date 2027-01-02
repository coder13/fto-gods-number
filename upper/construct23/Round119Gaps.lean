import Fto.Sliced
namespace Fto.Sliced.Construct23Round119Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round119Start : Rows
  | 0 => 0x050200
  | 1 => 0x070404
  | 2 => 0x010102
  | 3 => 0x030706
  | 4 => 0x050202
  | 5 => 0x030707
  | 6 => 0x000505
  | 7 => 0x060606
  | 8 => 0x060707
  | 9 => 0x020102
  | 10 => 0x070304
  | 11 => 0x050501
  | 12 => 0x040303
  | 13 => 0x000000
  | 14 => 0x030606
  | 15 => 0x010505
  | 16 => 0x010000
  | 17 => 0x070303
  | 18 => 0x020101
  | 19 => 0x040404
  | 20 => 0x020001
  | 21 => 0x060403
  | 22 => 0x000205
  | 23 => 0x040607
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1c1c1c
  | 29 => 0x1e1e1e
  | 30 => 0x222222
  | 31 => 0x1d1d1d
  | 32 => 0x202020
  | 33 => 0x212121
  | 34 => 0x232323
  | 35 => 0x1f1f1f
  | 36 => 0x242424
  | 37 => 0x252525
  | 38 => 0x252525
  | 39 => 0x292929
  | 40 => 0x252525
  | 41 => 0x292929
  | 42 => 0x262626
  | 43 => 0x262626
  | 44 => 0x262626
  | 45 => 0x2a2a2a
  | 46 => 0x272727
  | 47 => 0x2b2b2b
  | 48 => 0x2a2a2a
  | 49 => 0x282828
  | 50 => 0x272727
  | 51 => 0x292929
  | 52 => 0x242424
  | 53 => 0x242424
  | 54 => 0x282828
  | 55 => 0x272727
  | 56 => 0x282828
  | 57 => 0x2b2b2b
  | 58 => 0x2b2b2b
  | 59 => 0x2a2a2a
  | _ => 0
def round119 : Batch := ⟨3, round119Start,
  0x000000, [
  0x0d0202,
  0x010d05,
  0x010b03,
  0x0c0f09,
  0x0e0e02,
  0x090d0b,
  0x0d090c,
  0x00050a,
  0x050a05,
  0x010109,
  0x080202,
  0x060601,
  0x040704,
  0x010b03,
  0x030809,
  0x0d010d,
  0x090a08,
  0x000d05,
  0x050902,
  0x01020d,
  0x080000,
  0xff0509,
  0xff0a05]⟩
theorem round119Checked : good round119 = true := by decide +kernel
theorem count : round119.count = 3 := by decide +kernel
theorem within23 (i : Fin round119.count) : within (lane round119.start i.val) 23 := by
  have h := round119Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round119 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round119Gaps
#print axioms Fto.Sliced.Construct23Round119Gaps.within23
