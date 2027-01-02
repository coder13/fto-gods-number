import Fto.Sliced
namespace Fto.Sliced.Construct23Round39Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round39Start : Rows
  | 0 => 0x02
  | 1 => 0x04
  | 2 => 0x01
  | 3 => 0x07
  | 4 => 0x05
  | 5 => 0x03
  | 6 => 0x00
  | 7 => 0x06
  | 8 => 0x06
  | 9 => 0x02
  | 10 => 0x07
  | 11 => 0x05
  | 12 => 0x06
  | 13 => 0x00
  | 14 => 0x04
  | 15 => 0x02
  | 16 => 0x01
  | 17 => 0x03
  | 18 => 0x05
  | 19 => 0x07
  | 20 => 0x01
  | 21 => 0x04
  | 22 => 0x00
  | 23 => 0x03
  | 24 => 0x18
  | 25 => 0x1a
  | 26 => 0x22
  | 27 => 0x1b
  | 28 => 0x1e
  | 29 => 0x1f
  | 30 => 0x20
  | 31 => 0x23
  | 32 => 0x1c
  | 33 => 0x21
  | 34 => 0x19
  | 35 => 0x1d
  | 36 => 0x24
  | 37 => 0x26
  | 38 => 0x29
  | 39 => 0x24
  | 40 => 0x29
  | 41 => 0x25
  | 42 => 0x29
  | 43 => 0x26
  | 44 => 0x25
  | 45 => 0x27
  | 46 => 0x27
  | 47 => 0x27
  | 48 => 0x28
  | 49 => 0x28
  | 50 => 0x28
  | 51 => 0x26
  | 52 => 0x25
  | 53 => 0x24
  | 54 => 0x2a
  | 55 => 0x2a
  | 56 => 0x2a
  | 57 => 0x2b
  | 58 => 0x2b
  | 59 => 0x2b
  | _ => 0
def round39 : Batch := ⟨1, round39Start,
  0x00, [
  0x0f,
  0x06,
  0x00,
  0x0d,
  0x02,
  0x03,
  0x07,
  0x03,
  0x07,
  0x03,
  0x07,
  0x0a,
  0x05,
  0x08,
  0x07,
  0x0c,
  0x0e,
  0x04,
  0x0e,
  0x0b,
  0x0f]⟩
theorem round39Checked : good round39 = true := by decide +kernel
theorem count : round39.count = 1 := by decide +kernel
theorem within23 (i : Fin round39.count) : within (lane round39.start i.val) 23 := by
  have h := round39Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round39 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round39Gaps
#print axioms Fto.Sliced.Construct23Round39Gaps.within23
