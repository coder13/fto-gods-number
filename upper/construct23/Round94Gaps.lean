import Fto.Sliced
namespace Fto.Sliced.Construct23Round94Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round94Start : Rows
  | 0 => 0x020100010101
  | 1 => 0x060306040404
  | 2 => 0x000505000000
  | 3 => 0x040703030303
  | 4 => 0x000001050102
  | 5 => 0x060303060306
  | 6 => 0x050105020500
  | 7 => 0x030407070704
  | 8 => 0x070403030607
  | 9 => 0x050201050005
  | 10 => 0x060604070406
  | 11 => 0x020000010202
  | 12 => 0x030607060606
  | 13 => 0x010205000205
  | 14 => 0x040706040703
  | 15 => 0x000502020500
  | 16 => 0x010002020201
  | 17 => 0x030604040403
  | 18 => 0x050501010105
  | 19 => 0x070307070707
  | 20 => 0x010100050502
  | 21 => 0x070704030304
  | 22 => 0x020202000001
  | 23 => 0x040406060607
  | 24 => 0x181818181818
  | 25 => 0x191919191919
  | 26 => 0x1a1a1a1a1a1a
  | 27 => 0x1b1b1b1b1b1b
  | 28 => 0x1e1e1e1e1e1c
  | 29 => 0x2323231f1f20
  | 30 => 0x20202020201d
  | 31 => 0x1d1d1d232321
  | 32 => 0x1c1c1c1c1c23
  | 33 => 0x212121212122
  | 34 => 0x22222222221e
  | 35 => 0x1f1f1f1d1d1f
  | 36 => 0x242424242424
  | 37 => 0x252525262626
  | 38 => 0x252525292925
  | 39 => 0x292929242424
  | 40 => 0x242424292924
  | 41 => 0x292929242426
  | 42 => 0x262626262626
  | 43 => 0x292929252529
  | 44 => 0x252525252525
  | 45 => 0x2a2a2a2b2b27
  | 46 => 0x28282828282a
  | 47 => 0x2727272a2a2b
  | 48 => 0x282828272728
  | 49 => 0x2b2b2b2b2b27
  | 50 => 0x2727272a2a2b
  | 51 => 0x262626252525
  | 52 => 0x242424292929
  | 53 => 0x262626262629
  | 54 => 0x2a2a2a2b2b2a
  | 55 => 0x272727272728
  | 56 => 0x2b2b2b28282b
  | 57 => 0x2a2a2a272728
  | 58 => 0x2b2b2b2a2a2a
  | 59 => 0x282828282827
  | _ => 0
def round94 : Batch := ⟨6, round94Start,
  0x000000000009, [
  0x0c060f0e0d09,
  0x020c0a070c0b,
  0x0e090c0c000d,
  0x0a020f020107,
  0x0d050e05080a,
  0x010a050a040f,
  0x050109040902,
  0x02040d010508,
  0x0900080d0107,
  0x060d01090c04,
  0x0a08000f0901,
  0x040e06060404,
  0x0f0f070b0b05,
  0x0303040f0f00,
  0x080103050104,
  0x0a0a0a08080a,
  0x010900020a04,
  0x0a0009000108,
  0x080d0a010809,
  0x0908050a020d,
  0x0805010d0100,
  0x0a0208090802,
  0xffff0dffffff]⟩
theorem round94Checked : good round94 = true := by decide +kernel
theorem count : round94.count = 6 := by decide +kernel
theorem within23 (i : Fin round94.count) : within (lane round94.start i.val) 23 := by
  have h := round94Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round94 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round94Gaps
#print axioms Fto.Sliced.Construct23Round94Gaps.within23
