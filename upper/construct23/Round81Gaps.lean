import Fto.Sliced
namespace Fto.Sliced.Construct23Round81Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round81Start : Rows
  | 0 => 0x02
  | 1 => 0x06
  | 2 => 0x00
  | 3 => 0x04
  | 4 => 0x02
  | 5 => 0x04
  | 6 => 0x01
  | 7 => 0x07
  | 8 => 0x07
  | 9 => 0x05
  | 10 => 0x06
  | 11 => 0x02
  | 12 => 0x04
  | 13 => 0x00
  | 14 => 0x03
  | 15 => 0x01
  | 16 => 0x05
  | 17 => 0x03
  | 18 => 0x00
  | 19 => 0x06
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
  | 30 => 0x21
  | 31 => 0x1d
  | 32 => 0x23
  | 33 => 0x22
  | 34 => 0x20
  | 35 => 0x1f
  | 36 => 0x24
  | 37 => 0x26
  | 38 => 0x25
  | 39 => 0x26
  | 40 => 0x24
  | 41 => 0x29
  | 42 => 0x26
  | 43 => 0x29
  | 44 => 0x25
  | 45 => 0x28
  | 46 => 0x2b
  | 47 => 0x27
  | 48 => 0x28
  | 49 => 0x27
  | 50 => 0x2b
  | 51 => 0x24
  | 52 => 0x25
  | 53 => 0x29
  | 54 => 0x2a
  | 55 => 0x28
  | 56 => 0x2a
  | 57 => 0x27
  | 58 => 0x2a
  | 59 => 0x2b
  | _ => 0
def round81 : Batch := ⟨1, round81Start,
  0x01, [
  0x0c,
  0x0f,
  0x0b,
  0x0c,
  0x02,
  0x05,
  0x01,
  0x07,
  0x09,
  0x0d,
  0x02,
  0x0c,
  0x0d,
  0x0f,
  0x06,
  0x04,
  0x08,
  0x0d,
  0x0a,
  0x09,
  0x00,
  0x0a,
  0x08]⟩
theorem round81Checked : good round81 = true := by decide +kernel
theorem count : round81.count = 1 := by decide +kernel
theorem within23 (i : Fin round81.count) : within (lane round81.start i.val) 23 := by
  have h := round81Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round81 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round81Gaps
#print axioms Fto.Sliced.Construct23Round81Gaps.within23
