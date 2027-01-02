import Fto.Sliced
namespace Fto.Sliced.Construct23Round85Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round85Start : Rows
  | 0 => 0x0200
  | 1 => 0x0404
  | 2 => 0x0102
  | 3 => 0x0706
  | 4 => 0x0102
  | 5 => 0x0304
  | 6 => 0x0501
  | 7 => 0x0707
  | 8 => 0x0407
  | 9 => 0x0005
  | 10 => 0x0306
  | 11 => 0x0102
  | 12 => 0x0303
  | 13 => 0x0005
  | 14 => 0x0607
  | 15 => 0x0501
  | 16 => 0x0200
  | 17 => 0x0703
  | 18 => 0x0501
  | 19 => 0x0604
  | 20 => 0x0000
  | 21 => 0x0406
  | 22 => 0x0205
  | 23 => 0x0603
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x1e1e
  | 27 => 0x1f1f
  | 28 => 0x1a1a
  | 29 => 0x1d1d
  | 30 => 0x2222
  | 31 => 0x231c
  | 32 => 0x1b23
  | 33 => 0x1c1b
  | 34 => 0x2020
  | 35 => 0x2121
  | 36 => 0x2626
  | 37 => 0x2929
  | 38 => 0x2525
  | 39 => 0x2626
  | 40 => 0x2525
  | 41 => 0x2629
  | 42 => 0x2424
  | 43 => 0x2426
  | 44 => 0x2924
  | 45 => 0x2728
  | 46 => 0x2a2a
  | 47 => 0x2b27
  | 48 => 0x2a2a
  | 49 => 0x2728
  | 50 => 0x282b
  | 51 => 0x2929
  | 52 => 0x2424
  | 53 => 0x2525
  | 54 => 0x2828
  | 55 => 0x2727
  | 56 => 0x2b2b
  | 57 => 0x2a2a
  | 58 => 0x282b
  | 59 => 0x2b27
  | _ => 0
def round85 : Batch := ⟨2, round85Start,
  0x0000, [
  0x0708,
  0x0005,
  0x0a03,
  0x0c04,
  0x0b07,
  0x0f00,
  0x0805,
  0x0a02,
  0x0d05,
  0x0a04,
  0x0b00,
  0x080e,
  0x060c,
  0x0300,
  0x0802,
  0x0d07,
  0x0f04,
  0x0b06,
  0x0e04,
  0x0b06,
  0x0e04,
  0x0b0e,
  0x06ff]⟩
theorem round85Checked : good round85 = true := by decide +kernel
theorem count : round85.count = 2 := by decide +kernel
theorem within23 (i : Fin round85.count) : within (lane round85.start i.val) 23 := by
  have h := round85Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round85 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round85Gaps
#print axioms Fto.Sliced.Construct23Round85Gaps.within23
