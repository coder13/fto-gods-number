import Fto.Sliced
namespace Fto.Sliced.Construct23Round28Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round28Start : Rows
  | 0 => 0x00
  | 1 => 0x03
  | 2 => 0x01
  | 3 => 0x04
  | 4 => 0x05
  | 5 => 0x06
  | 6 => 0x02
  | 7 => 0x07
  | 8 => 0x06
  | 9 => 0x00
  | 10 => 0x04
  | 11 => 0x02
  | 12 => 0x03
  | 13 => 0x05
  | 14 => 0x07
  | 15 => 0x01
  | 16 => 0x00
  | 17 => 0x06
  | 18 => 0x05
  | 19 => 0x03
  | 20 => 0x02
  | 21 => 0x04
  | 22 => 0x01
  | 23 => 0x07
  | 24 => 0x18
  | 25 => 0x1a
  | 26 => 0x1b
  | 27 => 0x22
  | 28 => 0x1f
  | 29 => 0x1d
  | 30 => 0x21
  | 31 => 0x1e
  | 32 => 0x1c
  | 33 => 0x20
  | 34 => 0x23
  | 35 => 0x19
  | 36 => 0x25
  | 37 => 0x25
  | 38 => 0x25
  | 39 => 0x24
  | 40 => 0x29
  | 41 => 0x24
  | 42 => 0x29
  | 43 => 0x29
  | 44 => 0x26
  | 45 => 0x28
  | 46 => 0x28
  | 47 => 0x27
  | 48 => 0x2b
  | 49 => 0x27
  | 50 => 0x27
  | 51 => 0x24
  | 52 => 0x26
  | 53 => 0x26
  | 54 => 0x2b
  | 55 => 0x28
  | 56 => 0x2b
  | 57 => 0x2a
  | 58 => 0x2a
  | 59 => 0x2a
  | _ => 0
def round28 : Batch := ⟨1, round28Start,
  0x0a, [
  0x09,
  0x04,
  0x0f,
  0x06,
  0x05,
  0x09,
  0x0f,
  0x0d,
  0x09,
  0x0a,
  0x07,
  0x0c,
  0x01,
  0x0d,
  0x0b,
  0x0f,
  0x05,
  0x00,
  0x03,
  0x0f,
  0x04,
  0x07,
  0x03]⟩
theorem round28Checked : good round28 = true := by decide +kernel
theorem count : round28.count = 1 := by decide +kernel
theorem within23 (i : Fin round28.count) : within (lane round28.start i.val) 23 := by
  have h := round28Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round28 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round28Gaps
#print axioms Fto.Sliced.Construct23Round28Gaps.within23
