import Fto.Sliced
namespace Fto.Sliced.Construct23Round168Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round168Start : Rows
  | 0 => 0x050500
  | 1 => 0x070704
  | 2 => 0x010102
  | 3 => 0x030306
  | 4 => 0x020202
  | 5 => 0x070604
  | 6 => 0x050001
  | 7 => 0x060407
  | 8 => 0x060404
  | 9 => 0x000000
  | 10 => 0x040303
  | 11 => 0x020101
  | 12 => 0x040703
  | 13 => 0x000505
  | 14 => 0x030607
  | 15 => 0x010201
  | 16 => 0x020200
  | 17 => 0x040406
  | 18 => 0x010105
  | 19 => 0x070703
  | 20 => 0x050505
  | 21 => 0x030306
  | 22 => 0x000002
  | 23 => 0x060607
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1e1e1e
  | 29 => 0x1f1f1f
  | 30 => 0x202020
  | 31 => 0x232323
  | 32 => 0x1c1c1c
  | 33 => 0x212121
  | 34 => 0x222222
  | 35 => 0x1d1d1d
  | 36 => 0x262626
  | 37 => 0x252525
  | 38 => 0x242424
  | 39 => 0x292929
  | 40 => 0x252525
  | 41 => 0x292929
  | 42 => 0x242424
  | 43 => 0x242424
  | 44 => 0x262626
  | 45 => 0x272727
  | 46 => 0x272727
  | 47 => 0x272727
  | 48 => 0x282828
  | 49 => 0x282828
  | 50 => 0x282828
  | 51 => 0x262626
  | 52 => 0x292929
  | 53 => 0x252525
  | 54 => 0x2a2a2a
  | 55 => 0x2a2a2a
  | 56 => 0x2a2a2a
  | 57 => 0x2b2b2b
  | 58 => 0x2b2b2b
  | 59 => 0x2b2b2b
  | _ => 0
def round168 : Batch := ⟨3, round168Start,
  0x000000, [
  0x080008,
  0x0f080f,
  0x0f0a0a,
  0x090d0d,
  0x0d0001,
  0x0b0b07,
  0x0e0406,
  0x0b0b0b,
  0x0c060f,
  0x0b0b0e,
  0x060c03,
  0x050e09,
  0x040805,
  0x010502,
  0x000200,
  0x040b0f,
  0x03040e,
  0x070e07,
  0x0b0f04,
  0x070c06,
  0x0c0f0c,
  0x0b060b,
  0x0f07ff]⟩
theorem round168Checked : good round168 = true := by decide +kernel
theorem count : round168.count = 3 := by decide +kernel
theorem within23 (i : Fin round168.count) : within (lane round168.start i.val) 23 := by
  have h := round168Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round168 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round168Gaps
#print axioms Fto.Sliced.Construct23Round168Gaps.within23
