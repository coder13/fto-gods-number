import Fto.Sliced
namespace Fto.Sliced.Construct23Round48Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round48Start : Rows
  | 0 => 0x01
  | 1 => 0x04
  | 2 => 0x00
  | 3 => 0x03
  | 4 => 0x01
  | 5 => 0x07
  | 6 => 0x02
  | 7 => 0x04
  | 8 => 0x03
  | 9 => 0x00
  | 10 => 0x06
  | 11 => 0x05
  | 12 => 0x06
  | 13 => 0x00
  | 14 => 0x04
  | 15 => 0x02
  | 16 => 0x05
  | 17 => 0x06
  | 18 => 0x02
  | 19 => 0x07
  | 20 => 0x05
  | 21 => 0x07
  | 22 => 0x01
  | 23 => 0x03
  | 24 => 0x18
  | 25 => 0x19
  | 26 => 0x1a
  | 27 => 0x1b
  | 28 => 0x1c
  | 29 => 0x1e
  | 30 => 0x22
  | 31 => 0x1f
  | 32 => 0x20
  | 33 => 0x21
  | 34 => 0x1d
  | 35 => 0x23
  | 36 => 0x26
  | 37 => 0x29
  | 38 => 0x25
  | 39 => 0x29
  | 40 => 0x26
  | 41 => 0x24
  | 42 => 0x24
  | 43 => 0x25
  | 44 => 0x29
  | 45 => 0x27
  | 46 => 0x2a
  | 47 => 0x2b
  | 48 => 0x27
  | 49 => 0x28
  | 50 => 0x2a
  | 51 => 0x26
  | 52 => 0x25
  | 53 => 0x24
  | 54 => 0x2b
  | 55 => 0x28
  | 56 => 0x27
  | 57 => 0x28
  | 58 => 0x2b
  | 59 => 0x2a
  | _ => 0
def round48 : Batch := ⟨1, round48Start,
  0x00, [
  0x0d,
  0x0e,
  0x07,
  0x08,
  0x05,
  0x01,
  0x04,
  0x02,
  0x0d,
  0x0a,
  0x0f,
  0x0c,
  0x07,
  0x00,
  0x09,
  0x04,
  0x0b,
  0x06,
  0x0b,
  0x0c,
  0x0b,
  0x0f]⟩
theorem round48Checked : good round48 = true := by decide +kernel
theorem count : round48.count = 1 := by decide +kernel
theorem within23 (i : Fin round48.count) : within (lane round48.start i.val) 23 := by
  have h := round48Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round48 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round48Gaps
#print axioms Fto.Sliced.Construct23Round48Gaps.within23
