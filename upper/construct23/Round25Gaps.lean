import Fto.Sliced
namespace Fto.Sliced.Construct23Round25Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round25Start : Rows
  | 0 => 0x05
  | 1 => 0x07
  | 2 => 0x01
  | 3 => 0x03
  | 4 => 0x02
  | 5 => 0x06
  | 6 => 0x00
  | 7 => 0x04
  | 8 => 0x06
  | 9 => 0x05
  | 10 => 0x03
  | 11 => 0x00
  | 12 => 0x07
  | 13 => 0x02
  | 14 => 0x04
  | 15 => 0x01
  | 16 => 0x05
  | 17 => 0x06
  | 18 => 0x02
  | 19 => 0x07
  | 20 => 0x00
  | 21 => 0x03
  | 22 => 0x01
  | 23 => 0x04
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
def round25 : Batch := ⟨1, round25Start,
  0x06, [
  0x00,
  0x0f,
  0x09,
  0x0a,
  0x09,
  0x00,
  0x03,
  0x0c,
  0x0b,
  0x06,
  0x0a,
  0x0f,
  0x0d,
  0x0f,
  0x04,
  0x07,
  0x0b,
  0x00,
  0x05,
  0x00,
  0x0a,
  0x0d,
  0x02]⟩
theorem round25Checked : good round25 = true := by decide +kernel
theorem count : round25.count = 1 := by decide +kernel
theorem within23 (i : Fin round25.count) : within (lane round25.start i.val) 23 := by
  have h := round25Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round25 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round25Gaps
#print axioms Fto.Sliced.Construct23Round25Gaps.within23
