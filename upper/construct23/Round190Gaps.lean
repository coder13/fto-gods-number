import Fto.Sliced
namespace Fto.Sliced.Construct23Round190Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round190Start : Rows
  | 0 => 0x020101000000
  | 1 => 0x060404060603
  | 2 => 0x000000050501
  | 3 => 0x040303030304
  | 4 => 0x050505050105
  | 5 => 0x070703060703
  | 6 => 0x010100020200
  | 7 => 0x030306070406
  | 8 => 0x060403070403
  | 9 => 0x050205020205
  | 10 => 0x030607040607
  | 11 => 0x000001010001
  | 12 => 0x070707060706
  | 13 => 0x020205000502
  | 14 => 0x040406040607
  | 15 => 0x010102020205
  | 16 => 0x010501010101
  | 17 => 0x040307030307
  | 18 => 0x000002050502
  | 19 => 0x030604070704
  | 20 => 0x020202010102
  | 21 => 0x070706040406
  | 22 => 0x050500000000
  | 23 => 0x060604030304
  | 24 => 0x181818181818
  | 25 => 0x1a1a1a1a1a1a
  | 26 => 0x1f1f1f1f1f1f
  | 27 => 0x232323232323
  | 28 => 0x1b1b1b1b1b1b
  | 29 => 0x1e1e1e1e1e1e
  | 30 => 0x212121212121
  | 31 => 0x202020202020
  | 32 => 0x222222222222
  | 33 => 0x1d1d1d1d1d1d
  | 34 => 0x191919191919
  | 35 => 0x1c1c1c1c1c1c
  | 36 => 0x262626262626
  | 37 => 0x252525252525
  | 38 => 0x242424242424
  | 39 => 0x242424242424
  | 40 => 0x292929292929
  | 41 => 0x262626262626
  | 42 => 0x262626262626
  | 43 => 0x292929292929
  | 44 => 0x252525252525
  | 45 => 0x2b2b2b2b2b2b
  | 46 => 0x2b2b2b2b2b2b
  | 47 => 0x2b2b2b2b2b2b
  | 48 => 0x282828282828
  | 49 => 0x282828282828
  | 50 => 0x272727272727
  | 51 => 0x292929292929
  | 52 => 0x242424242424
  | 53 => 0x252525252525
  | 54 => 0x272727272727
  | 55 => 0x2a2a2a2a2a2a
  | 56 => 0x272727272727
  | 57 => 0x282828282828
  | 58 => 0x2a2a2a2a2a2a
  | 59 => 0x2a2a2a2a2a2a
  | _ => 0
def round190 : Batch := ⟨6, round190Start,
  0x070707070707, [
  0x010a0f060d07,
  0x0d0508020e08,
  0x000b0e0f0509,
  0x0404080a0307,
  0x0b03040e0c0e,
  0x0c0f0f080e03,
  0x070c040e040f,
  0x03080f040306,
  0x080e040f060b,
  0x0f07000c0d01,
  0x050606070600,
  0x09000006050f,
  0x020d02000202,
  0x0c0a07020c04,
  0x0f0306060706,
  0x0b04070c060f,
  0x070e0e030706,
  0x0b0c040e0303,
  0x0f060f0c0c0f,
  0x060406030f0e,
  0x0c07030603ff,
  0x0f06ff0bffff,
  0xffffff0fffff]⟩
theorem round190Checked : good round190 = true := by decide +kernel
theorem count : round190.count = 6 := by decide +kernel
theorem within23 (i : Fin round190.count) : within (lane round190.start i.val) 23 := by
  have h := round190Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round190 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round190Gaps
#print axioms Fto.Sliced.Construct23Round190Gaps.within23
