import Fto.Sliced
namespace Fto.Sliced.Construct23Round123Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round123Start : Rows
  | 0 => 0x00
  | 1 => 0x04
  | 2 => 0x02
  | 3 => 0x06
  | 4 => 0x01
  | 5 => 0x04
  | 6 => 0x00
  | 7 => 0x03
  | 8 => 0x03
  | 9 => 0x05
  | 10 => 0x07
  | 11 => 0x01
  | 12 => 0x07
  | 13 => 0x05
  | 14 => 0x06
  | 15 => 0x02
  | 16 => 0x02
  | 17 => 0x04
  | 18 => 0x01
  | 19 => 0x07
  | 20 => 0x05
  | 21 => 0x03
  | 22 => 0x00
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
  | 45 => 0x27
  | 46 => 0x2b
  | 47 => 0x2a
  | 48 => 0x2a
  | 49 => 0x2b
  | 50 => 0x28
  | 51 => 0x25
  | 52 => 0x29
  | 53 => 0x26
  | 54 => 0x28
  | 55 => 0x27
  | 56 => 0x2a
  | 57 => 0x2b
  | 58 => 0x27
  | 59 => 0x28
  | _ => 0
def round123 : Batch := ⟨1, round123Start,
  0x02, [
  0x0d,
  0x09,
  0x03,
  0x07,
  0x0e,
  0x03,
  0x0f,
  0x0c,
  0x0b,
  0x0d,
  0x09,
  0x07,
  0x03,
  0x09,
  0x08,
  0x0d,
  0x01,
  0x0d,
  0x08,
  0x09,
  0x02]⟩
theorem round123Checked : good round123 = true := by decide +kernel
theorem count : round123.count = 1 := by decide +kernel
theorem within23 (i : Fin round123.count) : within (lane round123.start i.val) 23 := by
  have h := round123Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round123 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round123Gaps
#print axioms Fto.Sliced.Construct23Round123Gaps.within23
