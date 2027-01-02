import Fto.Sliced
namespace Fto.Sliced.Construct23Round118Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round118Start : Rows
  | 0 => 0x0100
  | 1 => 0x0304
  | 2 => 0x0502
  | 3 => 0x0706
  | 4 => 0x0105
  | 5 => 0x0706
  | 6 => 0x0202
  | 7 => 0x0407
  | 8 => 0x0404
  | 9 => 0x0001
  | 10 => 0x0307
  | 11 => 0x0102
  | 12 => 0x0603
  | 13 => 0x0501
  | 14 => 0x0304
  | 15 => 0x0000
  | 16 => 0x0001
  | 17 => 0x0403
  | 18 => 0x0205
  | 19 => 0x0607
  | 20 => 0x0205
  | 21 => 0x0703
  | 22 => 0x0500
  | 23 => 0x0606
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
  | 36 => 0x2424
  | 37 => 0x2929
  | 38 => 0x2929
  | 39 => 0x2424
  | 40 => 0x2525
  | 41 => 0x2424
  | 42 => 0x2626
  | 43 => 0x2626
  | 44 => 0x2626
  | 45 => 0x2b2b
  | 46 => 0x2727
  | 47 => 0x2a2a
  | 48 => 0x2a2a
  | 49 => 0x2b2b
  | 50 => 0x2828
  | 51 => 0x2929
  | 52 => 0x2525
  | 53 => 0x2525
  | 54 => 0x2828
  | 55 => 0x2727
  | 56 => 0x2b2b
  | 57 => 0x2a2a
  | 58 => 0x2828
  | 59 => 0x2727
  | _ => 0
def round118 : Batch := ⟨2, round118Start,
  0x0000, [
  0x0505,
  0x0d0a,
  0x0605,
  0x040b,
  0x0507,
  0x010c,
  0x0806,
  0x090a,
  0x0d08,
  0x0009,
  0x0c02,
  0x0e00,
  0x0d0e,
  0x0b01,
  0x0104,
  0x050f,
  0x0802,
  0x0909,
  0x0d05,
  0x0000,
  0xff0d,
  0xff01,
  0xff08]⟩
theorem round118Checked : good round118 = true := by decide +kernel
theorem count : round118.count = 2 := by decide +kernel
theorem within23 (i : Fin round118.count) : within (lane round118.start i.val) 23 := by
  have h := round118Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round118 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round118Gaps
#print axioms Fto.Sliced.Construct23Round118Gaps.within23
