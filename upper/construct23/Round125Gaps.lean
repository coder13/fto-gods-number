import Fto.Sliced
namespace Fto.Sliced.Construct23Round125Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round125Start : Rows
  | 0 => 0x05
  | 1 => 0x07
  | 2 => 0x01
  | 3 => 0x03
  | 4 => 0x00
  | 5 => 0x06
  | 6 => 0x05
  | 7 => 0x03
  | 8 => 0x03
  | 9 => 0x01
  | 10 => 0x04
  | 11 => 0x00
  | 12 => 0x07
  | 13 => 0x02
  | 14 => 0x04
  | 15 => 0x01
  | 16 => 0x05
  | 17 => 0x06
  | 18 => 0x02
  | 19 => 0x07
  | 20 => 0x02
  | 21 => 0x06
  | 22 => 0x00
  | 23 => 0x04
  | 24 => 0x18
  | 25 => 0x19
  | 26 => 0x1a
  | 27 => 0x1b
  | 28 => 0x1e
  | 29 => 0x23
  | 30 => 0x20
  | 31 => 0x1d
  | 32 => 0x1c
  | 33 => 0x21
  | 34 => 0x22
  | 35 => 0x1f
  | 36 => 0x24
  | 37 => 0x25
  | 38 => 0x25
  | 39 => 0x29
  | 40 => 0x24
  | 41 => 0x29
  | 42 => 0x26
  | 43 => 0x29
  | 44 => 0x25
  | 45 => 0x27
  | 46 => 0x28
  | 47 => 0x2b
  | 48 => 0x2a
  | 49 => 0x28
  | 50 => 0x27
  | 51 => 0x26
  | 52 => 0x24
  | 53 => 0x26
  | 54 => 0x28
  | 55 => 0x2a
  | 56 => 0x2b
  | 57 => 0x2a
  | 58 => 0x27
  | 59 => 0x2b
  | _ => 0
def round125 : Batch := ⟨1, round125Start,
  0x00, [
  0x0f,
  0x01,
  0x01,
  0x0c,
  0x0e,
  0x09,
  0x0d,
  0x00,
  0x05,
  0x01,
  0x08,
  0x06,
  0x04,
  0x01,
  0x03,
  0x0d,
  0x09,
  0x00,
  0x05,
  0x01,
  0x08]⟩
theorem round125Checked : good round125 = true := by decide +kernel
theorem count : round125.count = 1 := by decide +kernel
theorem within23 (i : Fin round125.count) : within (lane round125.start i.val) 23 := by
  have h := round125Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round125 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round125Gaps
#print axioms Fto.Sliced.Construct23Round125Gaps.within23
