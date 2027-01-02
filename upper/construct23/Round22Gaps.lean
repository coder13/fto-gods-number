import Fto.Sliced
namespace Fto.Sliced.Construct23Round22Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round22Start : Rows
  | 0 => 0x050505050500
  | 1 => 0x070606060303
  | 2 => 0x010202020001
  | 3 => 0x030707070604
  | 4 => 0x010500000100
  | 5 => 0x070306040706
  | 6 => 0x020005020205
  | 7 => 0x040603060403
  | 8 => 0x060404040707
  | 9 => 0x050000000105
  | 10 => 0x030303030306
  | 11 => 0x000101010502
  | 12 => 0x040703070406
  | 13 => 0x020105020200
  | 14 => 0x060307040604
  | 15 => 0x000501010002
  | 16 => 0x010102050202
  | 17 => 0x040704070704
  | 18 => 0x000201010501
  | 19 => 0x030407030607
  | 20 => 0x050200000105
  | 21 => 0x060604060407
  | 22 => 0x020002050001
  | 23 => 0x070406030303
  | 24 => 0x181818181818
  | 25 => 0x1a1a1a1a1a1a
  | 26 => 0x222222222222
  | 27 => 0x1b1b1b1b1b1b
  | 28 => 0x212121212121
  | 29 => 0x1d1d1d1d1d1d
  | 30 => 0x1e1e1e1e1e1e
  | 31 => 0x1c1c1c1c1c1c
  | 32 => 0x202020202020
  | 33 => 0x1f1f1f1f1f1f
  | 34 => 0x191919191919
  | 35 => 0x232323232323
  | 36 => 0x262626262626
  | 37 => 0x242424242424
  | 38 => 0x242424242424
  | 39 => 0x262626262626
  | 40 => 0x252525252525
  | 41 => 0x292929292929
  | 42 => 0x292929292929
  | 43 => 0x252525252525
  | 44 => 0x242424242424
  | 45 => 0x282828282828
  | 46 => 0x2a2a2a2a2a2a
  | 47 => 0x272727272727
  | 48 => 0x2a2a2a2a2a2a
  | 49 => 0x272727272727
  | 50 => 0x2b2b2b2b2b2b
  | 51 => 0x252525252525
  | 52 => 0x262626262626
  | 53 => 0x292929292929
  | 54 => 0x2a2a2a2a2a2a
  | 55 => 0x282828282828
  | 56 => 0x272727272727
  | 57 => 0x2b2b2b2b2b2b
  | 58 => 0x282828282828
  | 59 => 0x2b2b2b2b2b2b
  | _ => 0
def round22 : Batch := ⟨6, round22Start,
  0x00000b000006, [
  0x0e080a040a0e,
  0x050a070e010a,
  0x0101060c0209,
  0x0200020a030d,
  0x0d020c090409,
  0x080e0b02030c,
  0x01070803060a,
  0x0a040b040b0c,
  0x080b050b0907,
  0x06010b0d0005,
  0x0f0002060500,
  0x0e090e0b010c,
  0x070a080c0009,
  0x0908010e0d0c,
  0x08020b030003,
  0x0c0c09020401,
  0x07060a090e00,
  0x0e0401020405,
  0x030f0a0d0302,
  0x040408090e09,
  0x0b0309020402,
  0x0f0e020d0305,
  0x060405010c0a]⟩
theorem round22Checked : good round22 = true := by decide +kernel
theorem count : round22.count = 6 := by decide +kernel
theorem within23 (i : Fin round22.count) : within (lane round22.start i.val) 23 := by
  have h := round22Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round22 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round22Gaps
#print axioms Fto.Sliced.Construct23Round22Gaps.within23
