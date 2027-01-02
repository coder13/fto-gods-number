import Fto.Sliced
namespace Fto.Sliced.Construct23Round126Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round126Start : Rows
  | 0 => 0x01
  | 1 => 0x04
  | 2 => 0x00
  | 3 => 0x03
  | 4 => 0x02
  | 5 => 0x06
  | 6 => 0x00
  | 7 => 0x04
  | 8 => 0x04
  | 9 => 0x01
  | 10 => 0x07
  | 11 => 0x02
  | 12 => 0x03
  | 13 => 0x05
  | 14 => 0x07
  | 15 => 0x01
  | 16 => 0x05
  | 17 => 0x03
  | 18 => 0x00
  | 19 => 0x06
  | 20 => 0x05
  | 21 => 0x06
  | 22 => 0x02
  | 23 => 0x07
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
  | 45 => 0x2a
  | 46 => 0x27
  | 47 => 0x2b
  | 48 => 0x2a
  | 49 => 0x2b
  | 50 => 0x28
  | 51 => 0x26
  | 52 => 0x24
  | 53 => 0x26
  | 54 => 0x28
  | 55 => 0x27
  | 56 => 0x2a
  | 57 => 0x2b
  | 58 => 0x27
  | 59 => 0x28
  | _ => 0
def round126 : Batch := ⟨1, round126Start,
  0x00, [
  0x0f,
  0x05,
  0x05,
  0x0f,
  0x0c,
  0x0d,
  0x08,
  0x01,
  0x00,
  0x05,
  0x09,
  0x04,
  0x07,
  0x05,
  0x03,
  0x08,
  0x0d,
  0x01,
  0x00,
  0x05,
  0x09]⟩
theorem round126Checked : good round126 = true := by decide +kernel
theorem count : round126.count = 1 := by decide +kernel
theorem within23 (i : Fin round126.count) : within (lane round126.start i.val) 23 := by
  have h := round126Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round126 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round126Gaps
#print axioms Fto.Sliced.Construct23Round126Gaps.within23
