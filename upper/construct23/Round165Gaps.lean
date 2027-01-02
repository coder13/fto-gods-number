import Fto.Sliced
namespace Fto.Sliced.Construct23Round165Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round165Start : Rows
  | 0 => 0x0505
  | 1 => 0x0707
  | 2 => 0x0101
  | 3 => 0x0303
  | 4 => 0x0505
  | 5 => 0x0606
  | 6 => 0x0202
  | 7 => 0x0707
  | 8 => 0x0403
  | 9 => 0x0100
  | 10 => 0x0706
  | 11 => 0x0205
  | 12 => 0x0403
  | 13 => 0x0201
  | 14 => 0x0604
  | 15 => 0x0000
  | 16 => 0x0102
  | 17 => 0x0406
  | 18 => 0x0000
  | 19 => 0x0304
  | 20 => 0x0502
  | 21 => 0x0304
  | 22 => 0x0001
  | 23 => 0x0607
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x1a1a
  | 27 => 0x1b1b
  | 28 => 0x1c1c
  | 29 => 0x1e1e
  | 30 => 0x2222
  | 31 => 0x2323
  | 32 => 0x2020
  | 33 => 0x2121
  | 34 => 0x1f1f
  | 35 => 0x1d1d
  | 36 => 0x2626
  | 37 => 0x2525
  | 38 => 0x2424
  | 39 => 0x2424
  | 40 => 0x2626
  | 41 => 0x2929
  | 42 => 0x2424
  | 43 => 0x2525
  | 44 => 0x2626
  | 45 => 0x2b2b
  | 46 => 0x2b2b
  | 47 => 0x2727
  | 48 => 0x2828
  | 49 => 0x2828
  | 50 => 0x2828
  | 51 => 0x2929
  | 52 => 0x2525
  | 53 => 0x2929
  | 54 => 0x2a2a
  | 55 => 0x2727
  | 56 => 0x2727
  | 57 => 0x2a2a
  | 58 => 0x2b2b
  | 59 => 0x2a2a
  | _ => 0
def round165 : Batch := ⟨2, round165Start,
  0x0000, [
  0x0d0d,
  0x0807,
  0x0f09,
  0x090a,
  0x0d0d,
  0x0b03,
  0x0e0c,
  0x0b07,
  0x0c04,
  0x0b0b,
  0x060f,
  0x0505,
  0x0402,
  0x0101,
  0x0003,
  0x040c,
  0x030b,
  0x0706,
  0x0b04,
  0x070e,
  0x0c0b,
  0x0b0f,
  0x0fff]⟩
theorem round165Checked : good round165 = true := by decide +kernel
theorem count : round165.count = 2 := by decide +kernel
theorem within23 (i : Fin round165.count) : within (lane round165.start i.val) 23 := by
  have h := round165Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round165 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round165Gaps
#print axioms Fto.Sliced.Construct23Round165Gaps.within23
