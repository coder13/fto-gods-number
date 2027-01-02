import Fto.Sliced
namespace Fto.Sliced.Construct23Round27Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round27Start : Rows
  | 0 => 0x0505
  | 1 => 0x0707
  | 2 => 0x0101
  | 3 => 0x0303
  | 4 => 0x0200
  | 5 => 0x0404
  | 6 => 0x0102
  | 7 => 0x0706
  | 8 => 0x0606
  | 9 => 0x0505
  | 10 => 0x0303
  | 11 => 0x0000
  | 12 => 0x0407
  | 13 => 0x0205
  | 14 => 0x0606
  | 15 => 0x0002
  | 16 => 0x0001
  | 17 => 0x0304
  | 18 => 0x0100
  | 19 => 0x0403
  | 20 => 0x0502
  | 21 => 0x0604
  | 22 => 0x0201
  | 23 => 0x0707
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x1b1b
  | 27 => 0x1a1a
  | 28 => 0x1c1c
  | 29 => 0x1e1e
  | 30 => 0x231d
  | 31 => 0x2222
  | 32 => 0x2121
  | 33 => 0x2020
  | 34 => 0x1d1f
  | 35 => 0x1f23
  | 36 => 0x2424
  | 37 => 0x2629
  | 38 => 0x2926
  | 39 => 0x2525
  | 40 => 0x2525
  | 41 => 0x2424
  | 42 => 0x2626
  | 43 => 0x2626
  | 44 => 0x2929
  | 45 => 0x2828
  | 46 => 0x2a2a
  | 47 => 0x2b2b
  | 48 => 0x2828
  | 49 => 0x2828
  | 50 => 0x2727
  | 51 => 0x2424
  | 52 => 0x2525
  | 53 => 0x2929
  | 54 => 0x2a2a
  | 55 => 0x272a
  | 56 => 0x272b
  | 57 => 0x2b27
  | 58 => 0x2b2b
  | 59 => 0x2a27
  | _ => 0
def round27 : Batch := ⟨2, round27Start,
  0x0804, [
  0x0b0a,
  0x020b,
  0x0801,
  0x0900,
  0x0801,
  0x0e07,
  0x030b,
  0x050d,
  0x070e,
  0x050d,
  0x020a,
  0x0900,
  0x0d05,
  0x0f06,
  0x030b,
  0x060f,
  0x0d05,
  0x0c04,
  0x0b03,
  0x0c04,
  0x0e07,
  0x0c04,
  0x0b03]⟩
theorem round27Checked : good round27 = true := by decide +kernel
theorem count : round27.count = 2 := by decide +kernel
theorem within23 (i : Fin round27.count) : within (lane round27.start i.val) 23 := by
  have h := round27Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round27 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round27Gaps
#print axioms Fto.Sliced.Construct23Round27Gaps.within23
