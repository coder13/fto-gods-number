import Fto.Sliced
namespace Fto.Sliced.Construct23Round88Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round88Start : Rows
  | 0 => 0x05010000
  | 1 => 0x03070604
  | 2 => 0x00020502
  | 3 => 0x06040306
  | 4 => 0x02010201
  | 5 => 0x06030707
  | 6 => 0x00050502
  | 7 => 0x04070604
  | 8 => 0x03060707
  | 9 => 0x01000105
  | 10 => 0x04040306
  | 11 => 0x00020502
  | 12 => 0x06030707
  | 13 => 0x02010201
  | 14 => 0x07040403
  | 15 => 0x05000105
  | 16 => 0x05050000
  | 17 => 0x07060403
  | 18 => 0x01020201
  | 19 => 0x03070604
  | 20 => 0x02050000
  | 21 => 0x04030306
  | 22 => 0x01000105
  | 23 => 0x07060403
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1c1c1c1c
  | 29 => 0x1e1e1e1e
  | 30 => 0x22222222
  | 31 => 0x1f1f1f1f
  | 32 => 0x20202020
  | 33 => 0x21212121
  | 34 => 0x1d1d1d1d
  | 35 => 0x23232323
  | 36 => 0x25252525
  | 37 => 0x29292929
  | 38 => 0x26262626
  | 39 => 0x24242424
  | 40 => 0x26262626
  | 41 => 0x29292929
  | 42 => 0x29292929
  | 43 => 0x25252525
  | 44 => 0x24242424
  | 45 => 0x2b2b2b2b
  | 46 => 0x2b2b2b2b
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x2b2b2b2b
  | 50 => 0x28282828
  | 51 => 0x25252525
  | 52 => 0x26262626
  | 53 => 0x24242424
  | 54 => 0x2a2a2a2a
  | 55 => 0x27272727
  | 56 => 0x2a2a2a2a
  | 57 => 0x2a2a2a2a
  | 58 => 0x28282828
  | 59 => 0x27272727
  | _ => 0
def round88 : Batch := ⟨4, round88Start,
  0x00000000, [
  0x0d0d0d0d,
  0x00080902,
  0x030e0008,
  0x0f070902,
  0x040c0800,
  0x0b06030e,
  0x00080e03,
  0x050d0b06,
  0x0008010a,
  0x0d050e03,
  0x00080c04,
  0x070f070f,
  0x0c040c04,
  0x08000f07,
  0x050d0e03,
  0x02090d05,
  0x070f0c04,
  0x040c010a,
  0x070f040c,
  0x0c04030e,
  0x070f0c04,
  0x0a010b06,
  0x0d05050d]⟩
theorem round88Checked : good round88 = true := by decide +kernel
theorem count : round88.count = 4 := by decide +kernel
theorem within23 (i : Fin round88.count) : within (lane round88.start i.val) 23 := by
  have h := round88Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round88 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round88Gaps
#print axioms Fto.Sliced.Construct23Round88Gaps.within23
