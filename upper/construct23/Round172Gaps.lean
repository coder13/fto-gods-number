import Fto.Sliced
namespace Fto.Sliced.Construct23Round172Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round172Start : Rows
  | 0 => 0x010100
  | 1 => 0x030304
  | 2 => 0x050502
  | 3 => 0x070706
  | 4 => 0x050501
  | 5 => 0x060604
  | 6 => 0x020200
  | 7 => 0x070703
  | 8 => 0x060406
  | 9 => 0x050205
  | 10 => 0x030603
  | 11 => 0x000000
  | 12 => 0x030304
  | 13 => 0x010101
  | 14 => 0x040407
  | 15 => 0x000002
  | 16 => 0x000105
  | 17 => 0x040706
  | 18 => 0x020202
  | 19 => 0x060407
  | 20 => 0x010001
  | 21 => 0x070603
  | 22 => 0x020505
  | 23 => 0x040307
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1e1e1e
  | 29 => 0x232323
  | 30 => 0x202020
  | 31 => 0x1d1d1d
  | 32 => 0x1c1c1c
  | 33 => 0x212121
  | 34 => 0x222222
  | 35 => 0x1f1f1f
  | 36 => 0x262626
  | 37 => 0x242424
  | 38 => 0x292929
  | 39 => 0x262626
  | 40 => 0x242424
  | 41 => 0x252525
  | 42 => 0x242424
  | 43 => 0x292929
  | 44 => 0x252525
  | 45 => 0x272727
  | 46 => 0x272727
  | 47 => 0x272727
  | 48 => 0x282828
  | 49 => 0x282828
  | 50 => 0x282828
  | 51 => 0x292929
  | 52 => 0x252525
  | 53 => 0x262626
  | 54 => 0x2a2a2a
  | 55 => 0x2a2a2a
  | 56 => 0x2a2a2a
  | 57 => 0x2b2b2b
  | 58 => 0x2b2b2b
  | 59 => 0x2b2b2b
  | _ => 0
def round172 : Batch := ⟨3, round172Start,
  0x000000, [
  0x070000,
  0x020f0f,
  0x010702,
  0x080501,
  0x03010d,
  0x0e030f,
  0x03040c,
  0x0c0303,
  0x030607,
  0x060304,
  0x040c0b,
  0x000905,
  0x090e09,
  0x0a0d0a,
  0x030808,
  0x0e0e07,
  0x040b04,
  0x070f0f,
  0x06030e,
  0x070f0c,
  0x0c0606,
  0x0f0303,
  0xff07ff]⟩
theorem round172Checked : good round172 = true := by decide +kernel
theorem count : round172.count = 3 := by decide +kernel
theorem within23 (i : Fin round172.count) : within (lane round172.start i.val) 23 := by
  have h := round172Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round172 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round172Gaps
#print axioms Fto.Sliced.Construct23Round172Gaps.within23
