import Fto.Sliced
namespace Fto.Sliced.Construct23Round121Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round121Start : Rows
  | 0 => 0x050000
  | 1 => 0x030404
  | 2 => 0x000202
  | 3 => 0x060606
  | 4 => 0x010201
  | 5 => 0x040707
  | 6 => 0x000502
  | 7 => 0x030604
  | 8 => 0x040703
  | 9 => 0x020201
  | 10 => 0x060404
  | 11 => 0x000100
  | 12 => 0x070406
  | 13 => 0x050002
  | 14 => 0x060307
  | 15 => 0x020105
  | 16 => 0x020101
  | 17 => 0x040303
  | 18 => 0x010505
  | 19 => 0x070707
  | 20 => 0x010000
  | 21 => 0x030606
  | 22 => 0x050505
  | 23 => 0x070303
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
  | 46 => 0x272727
  | 47 => 0x272727
  | 48 => 0x2a2a2a
  | 49 => 0x282828
  | 50 => 0x272727
  | 51 => 0x292929
  | 52 => 0x252525
  | 53 => 0x252525
  | 54 => 0x282828
  | 55 => 0x282828
  | 56 => 0x2b2b2b
  | 57 => 0x2b2b2b
  | 58 => 0x2b2b2b
  | 59 => 0x2a2a2a
  | _ => 0
def round121 : Batch := ⟨3, round121Start,
  0x000000, [
  0x0d0505,
  0x090e08,
  0x090805,
  0x070200,
  0x060703,
  0x010106,
  0x000001,
  0x0d0d0a,
  0x08090d,
  0x090509,
  0x050f0a,
  0x0e0a05,
  0x0f060a,
  0x09050e,
  0x0b0b03,
  0x000200,
  0x010901,
  0x0d0208,
  0x08050d,
  0x090900,
  0x050209,
  0xff0905,
  0xff0d08]⟩
theorem round121Checked : good round121 = true := by decide +kernel
theorem count : round121.count = 3 := by decide +kernel
theorem within23 (i : Fin round121.count) : within (lane round121.start i.val) 23 := by
  have h := round121Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round121 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round121Gaps
#print axioms Fto.Sliced.Construct23Round121Gaps.within23
