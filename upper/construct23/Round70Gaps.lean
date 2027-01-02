import Fto.Sliced
namespace Fto.Sliced.Construct23Round70Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round70Start : Rows
  | 0 => 0x0202
  | 1 => 0x0606
  | 2 => 0x0000
  | 3 => 0x0404
  | 4 => 0x0100
  | 5 => 0x0706
  | 6 => 0x0205
  | 7 => 0x0403
  | 8 => 0x0603
  | 9 => 0x0205
  | 10 => 0x0707
  | 11 => 0x0501
  | 12 => 0x0307
  | 13 => 0x0002
  | 14 => 0x0604
  | 15 => 0x0501
  | 16 => 0x0505
  | 17 => 0x0706
  | 18 => 0x0102
  | 19 => 0x0307
  | 20 => 0x0101
  | 21 => 0x0404
  | 22 => 0x0000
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
def round70 : Batch := ⟨2, round70Start,
  0x0000, [
  0x0d0d,
  0x090b,
  0x0602,
  0x0400,
  0x0f0d,
  0x0400,
  0x0103,
  0x0d0f,
  0x0103,
  0x0507,
  0x0103,
  0x0400,
  0x0705,
  0x0e0a,
  0x0507,
  0x090b,
  0x0507,
  0x0206,
  0x090b,
  0x0507,
  0x0a0e]⟩
theorem round70Checked : good round70 = true := by decide +kernel
theorem count : round70.count = 2 := by decide +kernel
theorem within23 (i : Fin round70.count) : within (lane round70.start i.val) 23 := by
  have h := round70Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round70 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round70Gaps
#print axioms Fto.Sliced.Construct23Round70Gaps.within23
