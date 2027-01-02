import Fto.Sliced
namespace Fto.Sliced.Construct23Round24Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round24Start : Rows
  | 0 => 0x020101000000
  | 1 => 0x040404060403
  | 2 => 0x010000050201
  | 3 => 0x070303030604
  | 4 => 0x000202020105
  | 5 => 0x060707040306
  | 6 => 0x050505010502
  | 7 => 0x030606070707
  | 8 => 0x060703030604
  | 9 => 0x020105010502
  | 10 => 0x070307040306
  | 11 => 0x050501000000
  | 12 => 0x040406070707
  | 13 => 0x000200050201
  | 14 => 0x030604060403
  | 15 => 0x010002020105
  | 16 => 0x020201020100
  | 17 => 0x060407060406
  | 18 => 0x000102000005
  | 19 => 0x040704040303
  | 20 => 0x050005050202
  | 21 => 0x070603070704
  | 22 => 0x010500010501
  | 23 => 0x030306030607
  | 24 => 0x181818181818
  | 25 => 0x1a1a1a1a1a1a
  | 26 => 0x1b1b1b1b1b1b
  | 27 => 0x222222222222
  | 28 => 0x1f1f1f1f1f1f
  | 29 => 0x1d1d1d1d1d1d
  | 30 => 0x212121212121
  | 31 => 0x1e1e1e1e1e1e
  | 32 => 0x1c1c1c1c1c1c
  | 33 => 0x202020202020
  | 34 => 0x232323232323
  | 35 => 0x191919191919
  | 36 => 0x252525252525
  | 37 => 0x252525252525
  | 38 => 0x252525252525
  | 39 => 0x242424242424
  | 40 => 0x292929292929
  | 41 => 0x242424242424
  | 42 => 0x292929292929
  | 43 => 0x292929292929
  | 44 => 0x262626262626
  | 45 => 0x282828282828
  | 46 => 0x282828282828
  | 47 => 0x272727272727
  | 48 => 0x2b2b2b2b2b2b
  | 49 => 0x272727272727
  | 50 => 0x272727272727
  | 51 => 0x242424242424
  | 52 => 0x262626262626
  | 53 => 0x262626262626
  | 54 => 0x2b2b2b2b2b2b
  | 55 => 0x282828282828
  | 56 => 0x2b2b2b2b2b2b
  | 57 => 0x2a2a2a2a2a2a
  | 58 => 0x2a2a2a2a2a2a
  | 59 => 0x2a2a2a2a2a2a
  | _ => 0
def round24 : Batch := ⟨6, round24Start,
  0x0a040904080a, [
  0x08080c070109,
  0x0301060a0f05,
  0x06000a0c010f,
  0x030a09060704,
  0x0f010c030807,
  0x090b030d0309,
  0x05010d0e0508,
  0x010c070b0e0d,
  0x0a0a0c090701,
  0x060102000d05,
  0x000d0c09020f,
  0x040109000606,
  0x000a0c070907,
  0x0d030e0a0400,
  0x080e0b000f0a,
  0x010a0f010d01,
  0x0f0f020b0706,
  0x0c0c09020c04,
  0x0f0600080f07,
  0x060b010a040b,
  0x040e00050b07,
  0x0e070102070e,
  0xff0405050307]⟩
theorem round24Checked : good round24 = true := by decide +kernel
theorem count : round24.count = 6 := by decide +kernel
theorem within23 (i : Fin round24.count) : within (lane round24.start i.val) 23 := by
  have h := round24Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round24 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round24Gaps
#print axioms Fto.Sliced.Construct23Round24Gaps.within23
