import Fto.Sliced
namespace Fto.Sliced.Construct23Round49Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round49Start : Rows
  | 0 => 0x02
  | 1 => 0x06
  | 2 => 0x00
  | 3 => 0x04
  | 4 => 0x01
  | 5 => 0x04
  | 6 => 0x00
  | 7 => 0x03
  | 8 => 0x06
  | 9 => 0x02
  | 10 => 0x07
  | 11 => 0x05
  | 12 => 0x06
  | 13 => 0x05
  | 14 => 0x03
  | 15 => 0x00
  | 16 => 0x02
  | 17 => 0x04
  | 18 => 0x01
  | 19 => 0x07
  | 20 => 0x05
  | 21 => 0x07
  | 22 => 0x01
  | 23 => 0x03
  | 24 => 0x18
  | 25 => 0x1a
  | 26 => 0x1e
  | 27 => 0x20
  | 28 => 0x1f
  | 29 => 0x1d
  | 30 => 0x23
  | 31 => 0x1b
  | 32 => 0x22
  | 33 => 0x19
  | 34 => 0x1c
  | 35 => 0x21
  | 36 => 0x26
  | 37 => 0x25
  | 38 => 0x25
  | 39 => 0x24
  | 40 => 0x25
  | 41 => 0x24
  | 42 => 0x29
  | 43 => 0x29
  | 44 => 0x29
  | 45 => 0x28
  | 46 => 0x28
  | 47 => 0x28
  | 48 => 0x27
  | 49 => 0x27
  | 50 => 0x2b
  | 51 => 0x26
  | 52 => 0x26
  | 53 => 0x24
  | 54 => 0x2b
  | 55 => 0x2a
  | 56 => 0x2b
  | 57 => 0x27
  | 58 => 0x2a
  | 59 => 0x2a
  | _ => 0
def round49 : Batch := ⟨1, round49Start,
  0x0b, [
  0x0e,
  0x0f,
  0x06,
  0x07,
  0x02,
  0x03,
  0x0c,
  0x07,
  0x01,
  0x07,
  0x0c,
  0x0a,
  0x03,
  0x0f,
  0x01,
  0x06,
  0x05,
  0x0a,
  0x05,
  0x08,
  0x02,
  0x01,
  0x0a]⟩
theorem round49Checked : good round49 = true := by decide +kernel
theorem count : round49.count = 1 := by decide +kernel
theorem within23 (i : Fin round49.count) : within (lane round49.start i.val) 23 := by
  have h := round49Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round49 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round49Gaps
#print axioms Fto.Sliced.Construct23Round49Gaps.within23
