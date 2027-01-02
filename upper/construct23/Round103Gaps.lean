import Fto.Sliced
namespace Fto.Sliced.Construct23Round103Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round103Start : Rows
  | 0 => 0x01000000
  | 1 => 0x04040404
  | 2 => 0x00020202
  | 3 => 0x03060606
  | 4 => 0x01050201
  | 5 => 0x07030703
  | 6 => 0x02000505
  | 7 => 0x04060607
  | 8 => 0x06070404
  | 9 => 0x05010100
  | 10 => 0x03030703
  | 11 => 0x00050201
  | 12 => 0x04040604
  | 13 => 0x02010501
  | 14 => 0x06070307
  | 15 => 0x00020002
  | 16 => 0x02020002
  | 17 => 0x07070307
  | 18 => 0x05050105
  | 19 => 0x06060406
  | 20 => 0x01000105
  | 21 => 0x03030303
  | 22 => 0x05010500
  | 23 => 0x07040706
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1c1c1c1c
  | 29 => 0x1e1e1e1e
  | 30 => 0x22222222
  | 31 => 0x1d1d1d1d
  | 32 => 0x20202020
  | 33 => 0x21212121
  | 34 => 0x23232323
  | 35 => 0x1f1f1f1f
  | 36 => 0x24242424
  | 37 => 0x25252525
  | 38 => 0x25252525
  | 39 => 0x29292929
  | 40 => 0x25252525
  | 41 => 0x29292929
  | 42 => 0x26262626
  | 43 => 0x26262626
  | 44 => 0x26262626
  | 45 => 0x28282828
  | 46 => 0x27272727
  | 47 => 0x2b2b2b2b
  | 48 => 0x2a2a2a2a
  | 49 => 0x27272727
  | 50 => 0x2b2b2b2b
  | 51 => 0x29292929
  | 52 => 0x24242424
  | 53 => 0x24242424
  | 54 => 0x28282828
  | 55 => 0x28282828
  | 56 => 0x2a2a2a2a
  | 57 => 0x27272727
  | 58 => 0x2a2a2a2a
  | 59 => 0x2b2b2b2b
  | _ => 0
def round103 : Batch := ⟨4, round103Start,
  0x00000000, [
  0x0a01040a,
  0x040d0a04,
  0x07090107,
  0x020a0209,
  0x050e0008,
  0x000f0d09,
  0x0a09090a,
  0x0d050c09,
  0x0f090200,
  0x0a050402,
  0x0809080f,
  0x0d050c0d,
  0x0207030c,
  0x0c060103,
  0x03030a0a,
  0x01080d0d,
  0x0d0d000a,
  0x08000500,
  0x0d02090d,
  0x09090808,
  0x0d0dff0d,
  0x0001ffff,
  0x020dffff]⟩
theorem round103Checked : good round103 = true := by decide +kernel
theorem count : round103.count = 4 := by decide +kernel
theorem within23 (i : Fin round103.count) : within (lane round103.start i.val) 23 := by
  have h := round103Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round103 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round103Gaps
#print axioms Fto.Sliced.Construct23Round103Gaps.within23
