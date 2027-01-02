import Fto.Sliced
namespace Fto.Sliced.Construct23Round107Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round107Start : Rows
  | 0 => 0x05000000
  | 1 => 0x03040404
  | 2 => 0x00020202
  | 3 => 0x06060606
  | 4 => 0x00050201
  | 5 => 0x03030703
  | 6 => 0x01000505
  | 7 => 0x04060607
  | 8 => 0x06070404
  | 9 => 0x02010100
  | 10 => 0x07030703
  | 11 => 0x05050201
  | 12 => 0x06060406
  | 13 => 0x00020002
  | 14 => 0x04070307
  | 15 => 0x02050105
  | 16 => 0x01000105
  | 17 => 0x03030303
  | 18 => 0x05010500
  | 19 => 0x07040706
  | 20 => 0x01010501
  | 21 => 0x07070307
  | 22 => 0x02020002
  | 23 => 0x04040604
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
  | 38 => 0x29292929
  | 39 => 0x24242424
  | 40 => 0x25252525
  | 41 => 0x24242424
  | 42 => 0x26262626
  | 43 => 0x26262626
  | 44 => 0x26262626
  | 45 => 0x28282828
  | 46 => 0x27272727
  | 47 => 0x28282828
  | 48 => 0x2a2a2a2a
  | 49 => 0x27272727
  | 50 => 0x2b2b2b2b
  | 51 => 0x29292929
  | 52 => 0x25252525
  | 53 => 0x25252525
  | 54 => 0x28282828
  | 55 => 0x2a2a2a2a
  | 56 => 0x2b2b2b2b
  | 57 => 0x27272727
  | 58 => 0x2a2a2a2a
  | 59 => 0x2b2b2b2b
  | _ => 0
def round107 : Batch := ⟨4, round107Start,
  0x00000000, [
  0x05050d0d,
  0x02050901,
  0x05020e08,
  0x0c050209,
  0x060a0d00,
  0x030d0a04,
  0x02040807,
  0x0107010e,
  0x0a03050d,
  0x000d0601,
  0x09040a02,
  0x08020e05,
  0x0b010009,
  0x0e0a060b,
  0x04050b00,
  0x0b090d0a,
  0x000c0208,
  0x050b0103,
  0x0a0f0806,
  0x050c090f,
  0x080b050c,
  0x05ff000b]⟩
theorem round107Checked : good round107 = true := by decide +kernel
theorem count : round107.count = 4 := by decide +kernel
theorem within23 (i : Fin round107.count) : within (lane round107.start i.val) 23 := by
  have h := round107Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round107 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round107Gaps
#print axioms Fto.Sliced.Construct23Round107Gaps.within23
