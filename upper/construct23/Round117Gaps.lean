import Fto.Sliced
namespace Fto.Sliced.Construct23Round117Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round117Start : Rows
  | 0 => 0x0100
  | 1 => 0x0404
  | 2 => 0x0002
  | 3 => 0x0306
  | 4 => 0x0005
  | 5 => 0x0406
  | 6 => 0x0202
  | 7 => 0x0607
  | 8 => 0x0304
  | 9 => 0x0001
  | 10 => 0x0607
  | 11 => 0x0502
  | 12 => 0x0706
  | 13 => 0x0205
  | 14 => 0x0403
  | 15 => 0x0100
  | 16 => 0x0101
  | 17 => 0x0304
  | 18 => 0x0500
  | 19 => 0x0703
  | 20 => 0x0501
  | 21 => 0x0603
  | 22 => 0x0205
  | 23 => 0x0707
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x1a1a
  | 27 => 0x1b1b
  | 28 => 0x1c1c
  | 29 => 0x1e1e
  | 30 => 0x2222
  | 31 => 0x1d1d
  | 32 => 0x2020
  | 33 => 0x2121
  | 34 => 0x2323
  | 35 => 0x1f1f
  | 36 => 0x2424
  | 37 => 0x2525
  | 38 => 0x2525
  | 39 => 0x2929
  | 40 => 0x2525
  | 41 => 0x2929
  | 42 => 0x2626
  | 43 => 0x2626
  | 44 => 0x2626
  | 45 => 0x2b2b
  | 46 => 0x2727
  | 47 => 0x2b2b
  | 48 => 0x2a2a
  | 49 => 0x2b2b
  | 50 => 0x2828
  | 51 => 0x2929
  | 52 => 0x2424
  | 53 => 0x2424
  | 54 => 0x2828
  | 55 => 0x2a2a
  | 56 => 0x2727
  | 57 => 0x2a2a
  | 58 => 0x2828
  | 59 => 0x2727
  | _ => 0
def round117 : Batch := ⟨2, round117Start,
  0x0000, [
  0x0502,
  0x0f0d,
  0x0c03,
  0x0d0e,
  0x0804,
  0x010f,
  0x0002,
  0x0501,
  0x0900,
  0x040a,
  0x0709,
  0x0507,
  0x0308,
  0x080c,
  0x0d06,
  0x010a,
  0x0000,
  0x050d,
  0x0909,
  0xff05,
  0xff08,
  0xff01]⟩
theorem round117Checked : good round117 = true := by decide +kernel
theorem count : round117.count = 2 := by decide +kernel
theorem within23 (i : Fin round117.count) : within (lane round117.start i.val) 23 := by
  have h := round117Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round117 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round117Gaps
#print axioms Fto.Sliced.Construct23Round117Gaps.within23
