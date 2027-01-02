import Fto.Sliced
namespace Fto.Sliced.Construct23Round75Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round75Start : Rows
  | 0 => 0x0501
  | 1 => 0x0604
  | 2 => 0x0200
  | 3 => 0x0703
  | 4 => 0x0102
  | 5 => 0x0406
  | 6 => 0x0000
  | 7 => 0x0304
  | 8 => 0x0703
  | 9 => 0x0105
  | 10 => 0x0307
  | 11 => 0x0501
  | 12 => 0x0603
  | 13 => 0x0500
  | 14 => 0x0306
  | 15 => 0x0005
  | 16 => 0x0202
  | 17 => 0x0404
  | 18 => 0x0101
  | 19 => 0x0707
  | 20 => 0x0205
  | 21 => 0x0606
  | 22 => 0x0002
  | 23 => 0x0407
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
  | 36 => 0x2424
  | 37 => 0x2626
  | 38 => 0x2424
  | 39 => 0x2525
  | 40 => 0x2525
  | 41 => 0x2929
  | 42 => 0x2626
  | 43 => 0x2424
  | 44 => 0x2626
  | 45 => 0x2727
  | 46 => 0x2b2b
  | 47 => 0x2b2b
  | 48 => 0x2828
  | 49 => 0x2a2a
  | 50 => 0x2828
  | 51 => 0x2525
  | 52 => 0x2929
  | 53 => 0x2929
  | 54 => 0x2a2a
  | 55 => 0x2727
  | 56 => 0x2727
  | 57 => 0x2a2a
  | 58 => 0x2b2b
  | 59 => 0x2828
  | _ => 0
def round75 : Batch := ⟨2, round75Start,
  0x0000, [
  0x090b,
  0x0d0c,
  0x040e,
  0x080d,
  0x0508,
  0x0002,
  0x0f05,
  0x0e00,
  0x0004,
  0x0e0a,
  0x0706,
  0x0c03,
  0x0e08,
  0x0d04,
  0x0108,
  0x0609,
  0x0f05,
  0x0409,
  0x0700,
  0x0605,
  0x0b00,
  0x0609,
  0x0cff]⟩
theorem round75Checked : good round75 = true := by decide +kernel
theorem count : round75.count = 2 := by decide +kernel
theorem within23 (i : Fin round75.count) : within (lane round75.start i.val) 23 := by
  have h := round75Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round75 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round75Gaps
#print axioms Fto.Sliced.Construct23Round75Gaps.within23
