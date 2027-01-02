import Fto.Sliced
namespace Fto.Sliced.Construct23Round68Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round68Start : Rows
  | 0 => 0x0000
  | 1 => 0x0404
  | 2 => 0x0202
  | 3 => 0x0606
  | 4 => 0x0501
  | 5 => 0x0603
  | 6 => 0x0205
  | 7 => 0x0707
  | 8 => 0x0304
  | 9 => 0x0101
  | 10 => 0x0407
  | 11 => 0x0002
  | 12 => 0x0706
  | 13 => 0x0205
  | 14 => 0x0403
  | 15 => 0x0100
  | 16 => 0x0505
  | 17 => 0x0306
  | 18 => 0x0002
  | 19 => 0x0607
  | 20 => 0x0501
  | 21 => 0x0704
  | 22 => 0x0100
  | 23 => 0x0303
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x1a1a
  | 27 => 0x1b1b
  | 28 => 0x1c1c
  | 29 => 0x1e1e
  | 30 => 0x2222
  | 31 => 0x1f1f
  | 32 => 0x2020
  | 33 => 0x2121
  | 34 => 0x1d1d
  | 35 => 0x2323
  | 36 => 0x2525
  | 37 => 0x2929
  | 38 => 0x2626
  | 39 => 0x2424
  | 40 => 0x2626
  | 41 => 0x2929
  | 42 => 0x2929
  | 43 => 0x2525
  | 44 => 0x2424
  | 45 => 0x2b2b
  | 46 => 0x2b2b
  | 47 => 0x2727
  | 48 => 0x2828
  | 49 => 0x2b2b
  | 50 => 0x2828
  | 51 => 0x2525
  | 52 => 0x2626
  | 53 => 0x2424
  | 54 => 0x2a2a
  | 55 => 0x2727
  | 56 => 0x2a2a
  | 57 => 0x2a2a
  | 58 => 0x2828
  | 59 => 0x2727
  | _ => 0
def round68 : Batch := ⟨2, round68Start,
  0x0000, [
  0x0d0d,
  0x0002,
  0x0105,
  0x080a,
  0x0105,
  0x0d09,
  0x090d,
  0x0002,
  0x0e0c,
  0x080a,
  0x0c0e,
  0x0e0c,
  0x0307,
  0x0c0e,
  0x0a08,
  0x0604,
  0x0200,
  0x0604,
  0x0b0f,
  0x0c0e,
  0x0501,
  0x090d]⟩
theorem round68Checked : good round68 = true := by decide +kernel
theorem count : round68.count = 2 := by decide +kernel
theorem within23 (i : Fin round68.count) : within (lane round68.start i.val) 23 := by
  have h := round68Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round68 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round68Gaps
#print axioms Fto.Sliced.Construct23Round68Gaps.within23
