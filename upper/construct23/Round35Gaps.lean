import Fto.Sliced
namespace Fto.Sliced.Construct23Round35Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round35Start : Rows
  | 0 => 0x0001
  | 1 => 0x0307
  | 2 => 0x0102
  | 3 => 0x0404
  | 4 => 0x0205
  | 5 => 0x0603
  | 6 => 0x0000
  | 7 => 0x0406
  | 8 => 0x0306
  | 9 => 0x0500
  | 10 => 0x0704
  | 11 => 0x0102
  | 12 => 0x0603
  | 13 => 0x0505
  | 14 => 0x0307
  | 15 => 0x0001
  | 16 => 0x0205
  | 17 => 0x0406
  | 18 => 0x0102
  | 19 => 0x0707
  | 20 => 0x0500
  | 21 => 0x0603
  | 22 => 0x0201
  | 23 => 0x0704
  | 24 => 0x1818
  | 25 => 0x1a1a
  | 26 => 0x1e1e
  | 27 => 0x2121
  | 28 => 0x1f1f
  | 29 => 0x201d
  | 30 => 0x2222
  | 31 => 0x1d1b
  | 32 => 0x2323
  | 33 => 0x1919
  | 34 => 0x1c1c
  | 35 => 0x1b20
  | 36 => 0x2525
  | 37 => 0x2924
  | 38 => 0x2426
  | 39 => 0x2924
  | 40 => 0x2525
  | 41 => 0x2629
  | 42 => 0x2929
  | 43 => 0x2626
  | 44 => 0x2424
  | 45 => 0x2728
  | 46 => 0x2b27
  | 47 => 0x282b
  | 48 => 0x2727
  | 49 => 0x2828
  | 50 => 0x2a2a
  | 51 => 0x2426
  | 52 => 0x2629
  | 53 => 0x2525
  | 54 => 0x2b2b
  | 55 => 0x2a2a
  | 56 => 0x2828
  | 57 => 0x2a2a
  | 58 => 0x2b2b
  | 59 => 0x2727
  | _ => 0
def round35 : Batch := ⟨2, round35Start,
  0x0a05, [
  0x0308,
  0x0402,
  0x0109,
  0x0f03,
  0x0104,
  0x060d,
  0x0b00,
  0x060a,
  0x0b0f,
  0x0805,
  0x0609,
  0x090f,
  0x0b09,
  0x0504,
  0x040a,
  0x020f,
  0x0f03,
  0x0002,
  0x0209,
  0x0105,
  0x0200,
  0x080a,
  0x0209]⟩
theorem round35Checked : good round35 = true := by decide +kernel
theorem count : round35.count = 2 := by decide +kernel
theorem within23 (i : Fin round35.count) : within (lane round35.start i.val) 23 := by
  have h := round35Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round35 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round35Gaps
#print axioms Fto.Sliced.Construct23Round35Gaps.within23
