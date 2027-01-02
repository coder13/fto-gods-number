import Fto.Sliced
namespace Fto.Sliced.Construct23RoundThreeGaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def roundThreeStart : Rows
  | 0 => 0x0101010102
  | 1 => 0x0307040306
  | 2 => 0x0502000500
  | 3 => 0x0704030704
  | 4 => 0x0005010002
  | 5 => 0x0403070607
  | 6 => 0x0200020505
  | 7 => 0x0606040306
  | 8 => 0x0403040607
  | 9 => 0x0101020202
  | 10 => 0x0704060704
  | 11 => 0x0200000501
  | 12 => 0x0307070303
  | 13 => 0x0005050101
  | 14 => 0x0606060404
  | 15 => 0x0502020000
  | 16 => 0x0101050205
  | 17 => 0x0403030407
  | 18 => 0x0005000101
  | 19 => 0x0307060703
  | 20 => 0x0200050205
  | 21 => 0x0704070603
  | 22 => 0x0502010000
  | 23 => 0x0606030406
  | 24 => 0x1818181818
  | 25 => 0x1c1a1a1919
  | 26 => 0x1a221f1e1a
  | 27 => 0x1f1b231f1b
  | 28 => 0x1d1e1b221c
  | 29 => 0x1b1f1e211e
  | 30 => 0x2320211c21
  | 31 => 0x1e23201d20
  | 32 => 0x201c221a23
  | 33 => 0x22211d2322
  | 34 => 0x191919201f
  | 35 => 0x211d1c1b1d
  | 36 => 0x2526242424
  | 37 => 0x2524262429
  | 38 => 0x2526252525
  | 39 => 0x2925262626
  | 40 => 0x2924242929
  | 41 => 0x2924292926
  | 42 => 0x2625252626
  | 43 => 0x2625262624
  | 44 => 0x2626292424
  | 45 => 0x2a272b2727
  | 46 => 0x2a272b282b
  | 47 => 0x27272b272b
  | 48 => 0x2b28282828
  | 49 => 0x2b2828282a
  | 50 => 0x2b2827272a
  | 51 => 0x2429252525
  | 52 => 0x2429292529
  | 53 => 0x2429242925
  | 54 => 0x282a272a2a
  | 55 => 0x272a2a2a2b
  | 56 => 0x272a272b27
  | 57 => 0x282b282b28
  | 58 => 0x2a2b2a2a27
  | 59 => 0x282b2a2b28
  | _ => 0
def roundThree : Batch := ⟨5, roundThreeStart,
  0x0400070300, [
  0x0900040e07,
  0x0509020f0b,
  0x080d0d0202,
  0x0a000f0801,
  0x07040b0907,
  0x0b07000f0e,
  0x0603010603,
  0x0c0f0c0306,
  0x000c01070f,
  0x010b070e02,
  0x0808010b00,
  0x0205080102,
  0x0901030008,
  0x0a08090f0d,
  0x040c050403,
  0x0e0303090d,
  0x030f0c0603,
  0x0f0e03040c,
  0xff070e060f,
  0xff04070406,
  0xff0f04060c,
  0xff030b030e,
  0xffff0e060c]⟩
theorem roundThreeChecked : good roundThree = true := by decide +kernel
theorem count : roundThree.count = 5 := by decide +kernel
theorem within23 (i : Fin roundThree.count) : within (lane roundThree.start i.val) 23 := by
  have h := roundThreeChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound roundThree h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23RoundThreeGaps
#print axioms Fto.Sliced.Construct23RoundThreeGaps.within23
