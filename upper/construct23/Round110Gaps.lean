import Fto.Sliced
namespace Fto.Sliced.Construct23Round110Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round110Start : Rows
  | 0 => 0x020000
  | 1 => 0x040404
  | 2 => 0x010202
  | 3 => 0x070606
  | 4 => 0x020501
  | 5 => 0x070707
  | 6 => 0x050102
  | 7 => 0x060304
  | 8 => 0x030406
  | 9 => 0x050102
  | 10 => 0x070707
  | 11 => 0x010205
  | 12 => 0x040404
  | 13 => 0x020000
  | 14 => 0x060303
  | 15 => 0x000101
  | 16 => 0x000000
  | 17 => 0x060606
  | 18 => 0x050505
  | 19 => 0x030303
  | 20 => 0x000205
  | 21 => 0x030707
  | 22 => 0x010501
  | 23 => 0x040603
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
  | 36 => 0x242424
  | 37 => 0x262626
  | 38 => 0x292929
  | 39 => 0x242424
  | 40 => 0x292929
  | 41 => 0x242424
  | 42 => 0x262626
  | 43 => 0x252525
  | 44 => 0x252525
  | 45 => 0x2a2a2a
  | 46 => 0x2b2b2b
  | 47 => 0x282828
  | 48 => 0x2a2a2a
  | 49 => 0x272727
  | 50 => 0x2b2b2b
  | 51 => 0x252525
  | 52 => 0x292929
  | 53 => 0x262626
  | 54 => 0x282828
  | 55 => 0x2b2b2b
  | 56 => 0x272727
  | 57 => 0x282828
  | 58 => 0x272727
  | 59 => 0x2a2a2a
  | _ => 0
def round110 : Batch := ⟨3, round110Start,
  0x000000, [
  0x0b0b0b,
  0x090509,
  0x000a01,
  0x010d00,
  0x0e0201,
  0x040608,
  0x070309,
  0x000c06,
  0x050903,
  0x080507,
  0x020009,
  0x0d0106,
  0x0a0d00,
  0x0f0f05,
  0x0c0208,
  0x060801,
  0x0f0a0d,
  0x02070e,
  0x01040f,
  0x080b0b,
  0x010e0e,
  0x0a0f0f,
  0x01ffff]⟩
theorem round110Checked : good round110 = true := by decide +kernel
theorem count : round110.count = 3 := by decide +kernel
theorem within23 (i : Fin round110.count) : within (lane round110.start i.val) 23 := by
  have h := round110Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round110 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round110Gaps
#print axioms Fto.Sliced.Construct23Round110Gaps.within23
