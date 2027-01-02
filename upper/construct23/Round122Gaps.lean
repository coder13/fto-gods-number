import Fto.Sliced
namespace Fto.Sliced.Construct23Round122Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round122Start : Rows
  | 0 => 0x020200
  | 1 => 0x070606
  | 2 => 0x050005
  | 3 => 0x060403
  | 4 => 0x050202
  | 5 => 0x070707
  | 6 => 0x010505
  | 7 => 0x030606
  | 8 => 0x060404
  | 9 => 0x050102
  | 10 => 0x030706
  | 11 => 0x000200
  | 12 => 0x040404
  | 13 => 0x020000
  | 14 => 0x060303
  | 15 => 0x000101
  | 16 => 0x000505
  | 17 => 0x030707
  | 18 => 0x010101
  | 19 => 0x040303
  | 20 => 0x010502
  | 21 => 0x070304
  | 22 => 0x020001
  | 23 => 0x040607
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1c1c1c
  | 29 => 0x1e1e1e
  | 30 => 0x222222
  | 31 => 0x232323
  | 32 => 0x202020
  | 33 => 0x212121
  | 34 => 0x1f1f1f
  | 35 => 0x1d1d1d
  | 36 => 0x242424
  | 37 => 0x292929
  | 38 => 0x292929
  | 39 => 0x242424
  | 40 => 0x252525
  | 41 => 0x242424
  | 42 => 0x262626
  | 43 => 0x262626
  | 44 => 0x262626
  | 45 => 0x2a2a2a
  | 46 => 0x2b2b2b
  | 47 => 0x2a2a2a
  | 48 => 0x282828
  | 49 => 0x2b2b2b
  | 50 => 0x272727
  | 51 => 0x292929
  | 52 => 0x252525
  | 53 => 0x252525
  | 54 => 0x2a2a2a
  | 55 => 0x282828
  | 56 => 0x272727
  | 57 => 0x2b2b2b
  | 58 => 0x282828
  | 59 => 0x272727
  | _ => 0
def round122 : Batch := ⟨3, round122Start,
  0x000000, [
  0x0d0a03,
  0x080808,
  0x08010f,
  0x04060d,
  0x070b01,
  0x000900,
  0x050501,
  0x090105,
  0x0d0201,
  0x080d07,
  0x01030b,
  0x0f080d,
  0x0c010b,
  0x08040a,
  0x0b010d,
  0x050508,
  0x000209,
  0x090005,
  0x0d0509,
  0x080202,
  0x010000,
  0xff0209]⟩
theorem round122Checked : good round122 = true := by decide +kernel
theorem count : round122.count = 3 := by decide +kernel
theorem within23 (i : Fin round122.count) : within (lane round122.start i.val) 23 := by
  have h := round122Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round122 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round122Gaps
#print axioms Fto.Sliced.Construct23Round122Gaps.within23
