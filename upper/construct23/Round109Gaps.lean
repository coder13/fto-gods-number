import Fto.Sliced
namespace Fto.Sliced.Construct23Round109Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round109Start : Rows
  | 0 => 0x0502
  | 1 => 0x0604
  | 2 => 0x0201
  | 3 => 0x0707
  | 4 => 0x0000
  | 5 => 0x0303
  | 6 => 0x0101
  | 7 => 0x0404
  | 8 => 0x0404
  | 9 => 0x0202
  | 10 => 0x0606
  | 11 => 0x0000
  | 12 => 0x0403
  | 13 => 0x0105
  | 14 => 0x0707
  | 15 => 0x0201
  | 16 => 0x0505
  | 17 => 0x0303
  | 18 => 0x0000
  | 19 => 0x0606
  | 20 => 0x0105
  | 21 => 0x0306
  | 22 => 0x0502
  | 23 => 0x0707
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x1a1a
  | 27 => 0x1b1b
  | 28 => 0x1e1e
  | 29 => 0x1f1f
  | 30 => 0x2020
  | 31 => 0x2323
  | 32 => 0x1c1c
  | 33 => 0x2121
  | 34 => 0x2222
  | 35 => 0x1d1d
  | 36 => 0x2424
  | 37 => 0x2626
  | 38 => 0x2929
  | 39 => 0x2424
  | 40 => 0x2929
  | 41 => 0x2424
  | 42 => 0x2626
  | 43 => 0x2525
  | 44 => 0x2525
  | 45 => 0x2828
  | 46 => 0x2a2a
  | 47 => 0x2b2b
  | 48 => 0x2b2b
  | 49 => 0x2a2a
  | 50 => 0x2727
  | 51 => 0x2525
  | 52 => 0x2929
  | 53 => 0x2626
  | 54 => 0x2727
  | 55 => 0x2828
  | 56 => 0x2b2b
  | 57 => 0x2a2a
  | 58 => 0x2828
  | 59 => 0x2727
  | _ => 0
def round109 : Batch := ⟨2, round109Start,
  0x0000, [
  0x0b02,
  0x0d0b,
  0x0509,
  0x000a,
  0x0501,
  0x0804,
  0x0d06,
  0x040b,
  0x060d,
  0x0702,
  0x0d00,
  0x0405,
  0x000a,
  0x020f,
  0x0801,
  0x0508,
  0x0a09,
  0x0c07,
  0x0f03,
  0x0e0e,
  0x0c0c,
  0x0f0f]⟩
theorem round109Checked : good round109 = true := by decide +kernel
theorem count : round109.count = 2 := by decide +kernel
theorem within23 (i : Fin round109.count) : within (lane round109.start i.val) 23 := by
  have h := round109Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round109 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round109Gaps
#print axioms Fto.Sliced.Construct23Round109Gaps.within23
