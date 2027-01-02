import Fto.Sliced
namespace Fto.Sliced.Construct23Round111Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round111Start : Rows
  | 0 => 0x010000
  | 1 => 0x040404
  | 2 => 0x000202
  | 3 => 0x030606
  | 4 => 0x020500
  | 5 => 0x040706
  | 6 => 0x010105
  | 7 => 0x070303
  | 8 => 0x060707
  | 9 => 0x000202
  | 10 => 0x040404
  | 11 => 0x020101
  | 12 => 0x070707
  | 13 => 0x050505
  | 14 => 0x060606
  | 15 => 0x020202
  | 16 => 0x000105
  | 17 => 0x060407
  | 18 => 0x050001
  | 19 => 0x030303
  | 20 => 0x010500
  | 21 => 0x030303
  | 22 => 0x050001
  | 23 => 0x070604
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1e1e1e
  | 29 => 0x232323
  | 30 => 0x202020
  | 31 => 0x1d1d1d
  | 32 => 0x1c1c1c
  | 33 => 0x212121
  | 34 => 0x222222
  | 35 => 0x1f1f1f
  | 36 => 0x242424
  | 37 => 0x252525
  | 38 => 0x252525
  | 39 => 0x292929
  | 40 => 0x242424
  | 41 => 0x292929
  | 42 => 0x262626
  | 43 => 0x292929
  | 44 => 0x252525
  | 45 => 0x282828
  | 46 => 0x2a2a2a
  | 47 => 0x2b2b2b
  | 48 => 0x2a2a2a
  | 49 => 0x272727
  | 50 => 0x2b2b2b
  | 51 => 0x262626
  | 52 => 0x242424
  | 53 => 0x262626
  | 54 => 0x282828
  | 55 => 0x2b2b2b
  | 56 => 0x272727
  | 57 => 0x282828
  | 58 => 0x272727
  | 59 => 0x2a2a2a
  | _ => 0
def round111 : Batch := ⟨3, round111Start,
  0x000000, [
  0x0f0f0f,
  0x01010d,
  0x0a0900,
  0x090a05,
  0x060908,
  0x0c020e,
  0x0b010f,
  0x0a0e04,
  0x0d0f01,
  0x020b0d,
  0x08010a,
  0x050e09,
  0x000a05,
  0x030d03,
  0x040208,
  0x0e0902,
  0x030500,
  0x08060b,
  0x09030c,
  0x020707,
  0x090606,
  0x000303,
  0x09ffff]⟩
theorem round111Checked : good round111 = true := by decide +kernel
theorem count : round111.count = 3 := by decide +kernel
theorem within23 (i : Fin round111.count) : within (lane round111.start i.val) 23 := by
  have h := round111Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round111 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round111Gaps
#print axioms Fto.Sliced.Construct23Round111Gaps.within23
