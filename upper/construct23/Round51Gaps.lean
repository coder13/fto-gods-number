import Fto.Sliced
namespace Fto.Sliced.Construct23Round51Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round51Start : Rows
  | 0 => 0x00
  | 1 => 0x03
  | 2 => 0x01
  | 3 => 0x04
  | 4 => 0x02
  | 5 => 0x07
  | 6 => 0x05
  | 7 => 0x06
  | 8 => 0x03
  | 9 => 0x05
  | 10 => 0x07
  | 11 => 0x01
  | 12 => 0x06
  | 13 => 0x00
  | 14 => 0x04
  | 15 => 0x02
  | 16 => 0x01
  | 17 => 0x07
  | 18 => 0x02
  | 19 => 0x04
  | 20 => 0x00
  | 21 => 0x06
  | 22 => 0x05
  | 23 => 0x03
  | 24 => 0x18
  | 25 => 0x19
  | 26 => 0x1a
  | 27 => 0x1b
  | 28 => 0x1e
  | 29 => 0x1f
  | 30 => 0x23
  | 31 => 0x20
  | 32 => 0x1c
  | 33 => 0x22
  | 34 => 0x21
  | 35 => 0x1d
  | 36 => 0x26
  | 37 => 0x25
  | 38 => 0x29
  | 39 => 0x29
  | 40 => 0x25
  | 41 => 0x24
  | 42 => 0x24
  | 43 => 0x24
  | 44 => 0x25
  | 45 => 0x27
  | 46 => 0x2b
  | 47 => 0x27
  | 48 => 0x2a
  | 49 => 0x28
  | 50 => 0x28
  | 51 => 0x26
  | 52 => 0x29
  | 53 => 0x26
  | 54 => 0x28
  | 55 => 0x2a
  | 56 => 0x2a
  | 57 => 0x2b
  | 58 => 0x27
  | 59 => 0x2b
  | _ => 0
def round51 : Batch := ⟨1, round51Start,
  0x06, [
  0x07,
  0x0b,
  0x0d,
  0x00,
  0x0f,
  0x03,
  0x00,
  0x06,
  0x02,
  0x0c,
  0x00,
  0x0a,
  0x0e,
  0x03,
  0x04,
  0x0f,
  0x0b,
  0x0d,
  0x06,
  0x07,
  0x04,
  0x0e,
  0x07]⟩
theorem round51Checked : good round51 = true := by decide +kernel
theorem count : round51.count = 1 := by decide +kernel
theorem within23 (i : Fin round51.count) : within (lane round51.start i.val) 23 := by
  have h := round51Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round51 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round51Gaps
#print axioms Fto.Sliced.Construct23Round51Gaps.within23
