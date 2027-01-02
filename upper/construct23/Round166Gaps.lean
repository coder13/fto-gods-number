import Fto.Sliced
namespace Fto.Sliced.Construct23Round166Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round166Start : Rows
  | 0 => 0x05010000
  | 1 => 0x07030404
  | 2 => 0x01050202
  | 3 => 0x03070606
  | 4 => 0x00020000
  | 5 => 0x03070303
  | 6 => 0x01050101
  | 7 => 0x04060404
  | 8 => 0x07040706
  | 9 => 0x02020202
  | 10 => 0x04060407
  | 11 => 0x01000105
  | 12 => 0x06040307
  | 13 => 0x02000002
  | 14 => 0x07030604
  | 15 => 0x05010501
  | 16 => 0x02010101
  | 17 => 0x06070303
  | 18 => 0x00020505
  | 19 => 0x04040707
  | 20 => 0x00000200
  | 21 => 0x06060706
  | 22 => 0x05050505
  | 23 => 0x03030603
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1c1c1c1c
  | 29 => 0x1e1e1e1e
  | 30 => 0x22222222
  | 31 => 0x23232323
  | 32 => 0x20202020
  | 33 => 0x21212121
  | 34 => 0x1f1f1f1f
  | 35 => 0x1d1d1d1d
  | 36 => 0x26262626
  | 37 => 0x25252525
  | 38 => 0x29292929
  | 39 => 0x25252525
  | 40 => 0x25252525
  | 41 => 0x24242424
  | 42 => 0x24242424
  | 43 => 0x26262626
  | 44 => 0x29292929
  | 45 => 0x2b2b2b2b
  | 46 => 0x2b2b2b2b
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x26262626
  | 52 => 0x24242424
  | 53 => 0x29292929
  | 54 => 0x2a2a2a2a
  | 55 => 0x27272727
  | 56 => 0x27272727
  | 57 => 0x2a2a2a2a
  | 58 => 0x2b2b2b2b
  | 59 => 0x2a2a2a2a
  | _ => 0
def round166 : Batch := ⟨4, round166Start,
  0x00000000, [
  0x0d050504,
  0x040a0c0d,
  0x0809080a,
  0x0a000909,
  0x09040b05,
  0x03070f0b,
  0x0e0b0b06,
  0x040c0e0b,
  0x060f0b07,
  0x0b03070b,
  0x0c08010e,
  0x0101060f,
  0x0202000d,
  0x00050501,
  0x030c0602,
  0x0e0f030b,
  0x0b040406,
  0x07060b0f,
  0x0607040c,
  0x0f0e0e0e,
  0x0b0b0b0c,
  0x0cff0c07,
  0xffffff04]⟩
theorem round166Checked : good round166 = true := by decide +kernel
theorem count : round166.count = 4 := by decide +kernel
theorem within23 (i : Fin round166.count) : within (lane round166.start i.val) 23 := by
  have h := round166Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round166 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round166Gaps
#print axioms Fto.Sliced.Construct23Round166Gaps.within23
