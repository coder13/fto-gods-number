import Fto.Sliced
namespace Fto.Sliced.Construct23Round127Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round127Start : Rows
  | 0 => 0x01010000
  | 1 => 0x07040303
  | 2 => 0x02000101
  | 3 => 0x04030404
  | 4 => 0x00000100
  | 5 => 0x04060706
  | 6 => 0x02050205
  | 7 => 0x06030403
  | 8 => 0x03070607
  | 9 => 0x01010001
  | 10 => 0x04030403
  | 11 => 0x00050205
  | 12 => 0x07070606
  | 13 => 0x01050202
  | 14 => 0x03060707
  | 15 => 0x05020505
  | 16 => 0x02020502
  | 17 => 0x07040304
  | 18 => 0x05010001
  | 19 => 0x06070607
  | 20 => 0x00000100
  | 21 => 0x06040304
  | 22 => 0x05020502
  | 23 => 0x03060706
  | 24 => 0x18181818
  | 25 => 0x1a1a1a1a
  | 26 => 0x1f1f1f1f
  | 27 => 0x23232323
  | 28 => 0x1b1b1b1b
  | 29 => 0x1e1e1e1e
  | 30 => 0x21212121
  | 31 => 0x20202020
  | 32 => 0x22222222
  | 33 => 0x1d1d1d1d
  | 34 => 0x19191919
  | 35 => 0x1c1c1c1c
  | 36 => 0x25252525
  | 37 => 0x24242424
  | 38 => 0x26262626
  | 39 => 0x29292929
  | 40 => 0x26262626
  | 41 => 0x24242424
  | 42 => 0x29292929
  | 43 => 0x25252525
  | 44 => 0x26262626
  | 45 => 0x2b2b2b2b
  | 46 => 0x2b2b2b2b
  | 47 => 0x2b2b2b2b
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x27272727
  | 51 => 0x24242424
  | 52 => 0x25252525
  | 53 => 0x29292929
  | 54 => 0x27272727
  | 55 => 0x2a2a2a2a
  | 56 => 0x27272727
  | 57 => 0x28282828
  | 58 => 0x2a2a2a2a
  | 59 => 0x2a2a2a2a
  | _ => 0
def round127 : Batch := ⟨4, round127Start,
  0x07070707, [
  0x05050d05,
  0x0909010c,
  0x08000d0e,
  0x0c0c0f04,
  0x0f0e0409,
  0x0c0f0307,
  0x0f04070b,
  0x0c060c06,
  0x00070b0f,
  0x0f080503,
  0x01010901,
  0x0d0d050d,
  0x02020202,
  0x070c030e,
  0x0607060c,
  0x04040407,
  0x070e0e0b,
  0x0e04070e,
  0x070e060c,
  0x0303ff0b,
  0x06ffffff,
  0x07ffffff]⟩
theorem round127Checked : good round127 = true := by decide +kernel
theorem count : round127.count = 4 := by decide +kernel
theorem within23 (i : Fin round127.count) : within (lane round127.start i.val) 23 := by
  have h := round127Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round127 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round127Gaps
#print axioms Fto.Sliced.Construct23Round127Gaps.within23
