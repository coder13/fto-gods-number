import Fto.Sliced
namespace Fto.Sliced.Construct23Round76Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round76Start : Rows
  | 0 => 0x01
  | 1 => 0x03
  | 2 => 0x05
  | 3 => 0x07
  | 4 => 0x01
  | 5 => 0x04
  | 6 => 0x00
  | 7 => 0x03
  | 8 => 0x06
  | 9 => 0x02
  | 10 => 0x07
  | 11 => 0x05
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
  | 30 => 0x20
  | 31 => 0x23
  | 32 => 0x1c
  | 33 => 0x21
  | 34 => 0x22
  | 35 => 0x1d
  | 36 => 0x24
  | 37 => 0x26
  | 38 => 0x29
  | 39 => 0x24
  | 40 => 0x29
  | 41 => 0x24
  | 42 => 0x26
  | 43 => 0x25
  | 44 => 0x25
  | 45 => 0x2b
  | 46 => 0x28
  | 47 => 0x27
  | 48 => 0x27
  | 49 => 0x28
  | 50 => 0x2a
  | 51 => 0x25
  | 52 => 0x29
  | 53 => 0x26
  | 54 => 0x2b
  | 55 => 0x2a
  | 56 => 0x28
  | 57 => 0x27
  | 58 => 0x2a
  | 59 => 0x2b
  | _ => 0
def round76 : Batch := ⟨1, round76Start,
  0x00, [
  0x0b,
  0x08,
  0x0f,
  0x06,
  0x08,
  0x0d,
  0x0a,
  0x04,
  0x08,
  0x0c,
  0x0a,
  0x04,
  0x0a,
  0x01,
  0x03,
  0x0e,
  0x09,
  0x08,
  0x01,
  0x00,
  0x06,
  0x05,
  0x09]⟩
theorem round76Checked : good round76 = true := by decide +kernel
theorem count : round76.count = 1 := by decide +kernel
theorem within23 (i : Fin round76.count) : within (lane round76.start i.val) 23 := by
  have h := round76Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round76 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round76Gaps
#print axioms Fto.Sliced.Construct23Round76Gaps.within23
