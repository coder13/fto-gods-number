import Fto.Sliced
namespace Fto.Sliced.Construct23Round164Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round164Start : Rows
  | 0 => 0x02020202
  | 1 => 0x07060604
  | 2 => 0x05000001
  | 3 => 0x06040407
  | 4 => 0x01020002
  | 5 => 0x04070307
  | 6 => 0x00050105
  | 7 => 0x03060406
  | 8 => 0x04030303
  | 9 => 0x01000000
  | 10 => 0x07060606
  | 11 => 0x02050505
  | 12 => 0x06040604
  | 13 => 0x00000200
  | 14 => 0x04030703
  | 15 => 0x02010501
  | 16 => 0x05020505
  | 17 => 0x07040707
  | 18 => 0x01010101
  | 19 => 0x03070303
  | 20 => 0x05050202
  | 21 => 0x03070406
  | 22 => 0x00010100
  | 23 => 0x06030704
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
  | 36 => 0x24242424
  | 37 => 0x29292929
  | 38 => 0x24242424
  | 39 => 0x25252525
  | 40 => 0x26262626
  | 41 => 0x29292929
  | 42 => 0x26262626
  | 43 => 0x25252525
  | 44 => 0x29292929
  | 45 => 0x2b2b2b2b
  | 46 => 0x2b2b2b2b
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x26262626
  | 52 => 0x24242424
  | 53 => 0x25252525
  | 54 => 0x2a2a2a2a
  | 55 => 0x27272727
  | 56 => 0x27272727
  | 57 => 0x2a2a2a2a
  | 58 => 0x2b2b2b2b
  | 59 => 0x2a2a2a2a
  | _ => 0
def round164 : Batch := ⟨4, round164Start,
  0x00000000, [
  0x0d0d0d0d,
  0x09090606,
  0x0a0e0d0a,
  0x080d0a08,
  0x05080801,
  0x060b030b,
  0x040c0f07,
  0x0b0b060b,
  0x0e0f0704,
  0x0c0b0b0b,
  0x03040e0f,
  0x0d00000c,
  0x00070209,
  0x02050500,
  0x01010302,
  0x0e070f0b,
  0x0c030b07,
  0x0606040c,
  0x070b070e,
  0x04060c0f,
  0x0f0f0b0e,
  0x0b0b0e04,
  0xff0eff06]⟩
theorem round164Checked : good round164 = true := by decide +kernel
theorem count : round164.count = 4 := by decide +kernel
theorem within23 (i : Fin round164.count) : within (lane round164.start i.val) 23 := by
  have h := round164Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round164 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round164Gaps
#print axioms Fto.Sliced.Construct23Round164Gaps.within23
