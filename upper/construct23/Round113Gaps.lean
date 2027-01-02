import Fto.Sliced
namespace Fto.Sliced.Construct23Round113Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round113Start : Rows
  | 0 => 0x0101
  | 1 => 0x0703
  | 2 => 0x0205
  | 3 => 0x0407
  | 4 => 0x0202
  | 5 => 0x0707
  | 6 => 0x0505
  | 7 => 0x0606
  | 8 => 0x0404
  | 9 => 0x0202
  | 10 => 0x0606
  | 11 => 0x0000
  | 12 => 0x0304
  | 13 => 0x0101
  | 14 => 0x0407
  | 15 => 0x0002
  | 16 => 0x0000
  | 17 => 0x0606
  | 18 => 0x0505
  | 19 => 0x0303
  | 20 => 0x0500
  | 21 => 0x0703
  | 22 => 0x0101
  | 23 => 0x0304
  | 24 => 0x1818
  | 25 => 0x1a1a
  | 26 => 0x2222
  | 27 => 0x1b1b
  | 28 => 0x1f1f
  | 29 => 0x1d1d
  | 30 => 0x1e1e
  | 31 => 0x2121
  | 32 => 0x2020
  | 33 => 0x1c1c
  | 34 => 0x1919
  | 35 => 0x2323
  | 36 => 0x2424
  | 37 => 0x2929
  | 38 => 0x2626
  | 39 => 0x2929
  | 40 => 0x2424
  | 41 => 0x2626
  | 42 => 0x2525
  | 43 => 0x2525
  | 44 => 0x2424
  | 45 => 0x2828
  | 46 => 0x2727
  | 47 => 0x2828
  | 48 => 0x2828
  | 49 => 0x2b2b
  | 50 => 0x2b2b
  | 51 => 0x2626
  | 52 => 0x2525
  | 53 => 0x2929
  | 54 => 0x2a2a
  | 55 => 0x2a2a
  | 56 => 0x2a2a
  | 57 => 0x2727
  | 58 => 0x2727
  | 59 => 0x2b2b
  | _ => 0
def round113 : Batch := ⟨2, round113Start,
  0x0000, [
  0x0e0e,
  0x0c07,
  0x040b,
  0x060f,
  0x0403,
  0x0e05,
  0x0c02,
  0x0508,
  0x020c,
  0x0107,
  0x0c06,
  0x0504,
  0x060f,
  0x0709,
  0x0e03,
  0x040e,
  0x0f0b,
  0x0d01,
  0x0900,
  0x0a0a,
  0x0d0d,
  0x0909]⟩
theorem round113Checked : good round113 = true := by decide +kernel
theorem count : round113.count = 2 := by decide +kernel
theorem within23 (i : Fin round113.count) : within (lane round113.start i.val) 23 := by
  have h := round113Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round113 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round113Gaps
#print axioms Fto.Sliced.Construct23Round113Gaps.within23
