import Fto.Sliced
namespace Fto.Sliced.Construct23Round120Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round120Start : Rows
  | 0 => 0x020200
  | 1 => 0x060403
  | 2 => 0x000101
  | 3 => 0x040704
  | 4 => 0x020000
  | 5 => 0x070304
  | 6 => 0x050102
  | 7 => 0x060406
  | 8 => 0x040304
  | 9 => 0x010501
  | 10 => 0x070707
  | 11 => 0x020102
  | 12 => 0x060606
  | 13 => 0x050005
  | 14 => 0x030403
  | 15 => 0x000200
  | 16 => 0x000205
  | 17 => 0x030706
  | 18 => 0x010502
  | 19 => 0x040607
  | 20 => 0x050505
  | 21 => 0x070307
  | 22 => 0x010001
  | 23 => 0x030603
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
  | 46 => 0x2b2b2b
  | 47 => 0x272727
  | 48 => 0x282828
  | 49 => 0x2b2b2b
  | 50 => 0x272727
  | 51 => 0x292929
  | 52 => 0x242424
  | 53 => 0x242424
  | 54 => 0x2a2a2a
  | 55 => 0x2a2a2a
  | 56 => 0x282828
  | 57 => 0x2b2b2b
  | 58 => 0x282828
  | 59 => 0x272727
  | _ => 0
def round120 : Batch := ⟨3, round120Start,
  0x000000, [
  0x070d01,
  0x01000d,
  0x0a0009,
  0x0e0e0b,
  0x080f0f,
  0x090808,
  0x050902,
  0x000505,
  0x0d0100,
  0x060002,
  0x020d0d,
  0x0f0702,
  0x0d0607,
  0x03000b,
  0x0a0309,
  0x000908,
  0x0a0801,
  0x0d0505,
  0x000109,
  0x0a0000,
  0x000d0d,
  0x05ff01]⟩
theorem round120Checked : good round120 = true := by decide +kernel
theorem count : round120.count = 3 := by decide +kernel
theorem within23 (i : Fin round120.count) : within (lane round120.start i.val) 23 := by
  have h := round120Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round120 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round120Gaps
#print axioms Fto.Sliced.Construct23Round120Gaps.within23
