import Fto.Sliced
namespace Fto.Sliced.Construct23Round124Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round124Start : Rows
  | 0 => 0x02
  | 1 => 0x04
  | 2 => 0x01
  | 3 => 0x07
  | 4 => 0x05
  | 5 => 0x06
  | 6 => 0x02
  | 7 => 0x07
  | 8 => 0x03
  | 9 => 0x00
  | 10 => 0x06
  | 11 => 0x05
  | 12 => 0x03
  | 13 => 0x01
  | 14 => 0x04
  | 15 => 0x00
  | 16 => 0x01
  | 17 => 0x03
  | 18 => 0x05
  | 19 => 0x07
  | 20 => 0x00
  | 21 => 0x04
  | 22 => 0x02
  | 23 => 0x06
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
  | 45 => 0x28
  | 46 => 0x2b
  | 47 => 0x27
  | 48 => 0x2a
  | 49 => 0x28
  | 50 => 0x27
  | 51 => 0x25
  | 52 => 0x29
  | 53 => 0x26
  | 54 => 0x28
  | 55 => 0x2a
  | 56 => 0x2b
  | 57 => 0x2a
  | 58 => 0x27
  | 59 => 0x2b
  | _ => 0
def round124 : Batch := ⟨1, round124Start,
  0x00, [
  0x0b,
  0x0d,
  0x0d,
  0x03,
  0x04,
  0x05,
  0x02,
  0x09,
  0x0a,
  0x0d,
  0x01,
  0x0c,
  0x0b,
  0x0d,
  0x0f,
  0x02,
  0x05,
  0x09,
  0x0a,
  0x0d,
  0x01]⟩
theorem round124Checked : good round124 = true := by decide +kernel
theorem count : round124.count = 1 := by decide +kernel
theorem within23 (i : Fin round124.count) : within (lane round124.start i.val) 23 := by
  have h := round124Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round124 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round124Gaps
#print axioms Fto.Sliced.Construct23Round124Gaps.within23
