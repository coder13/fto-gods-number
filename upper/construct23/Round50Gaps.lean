import Fto.Sliced
namespace Fto.Sliced.Construct23Round50Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round50Start : Rows
  | 0 => 0x010001010201
  | 1 => 0x040604040603
  | 2 => 0x000500000005
  | 3 => 0x030303030407
  | 4 => 0x050201010002
  | 5 => 0x030603030606
  | 6 => 0x000005050500
  | 7 => 0x060407070304
  | 8 => 0x040404070703
  | 9 => 0x020101050100
  | 10 => 0x060707060306
  | 11 => 0x000202020505
  | 12 => 0x060706070707
  | 13 => 0x020502020205
  | 14 => 0x070607040406
  | 15 => 0x050205010102
  | 16 => 0x050000000501
  | 17 => 0x070306040604
  | 18 => 0x010105020200
  | 19 => 0x030403060703
  | 20 => 0x020500000001
  | 21 => 0x040704060307
  | 22 => 0x010102050102
  | 23 => 0x070306030404
  | 24 => 0x181818181818
  | 25 => 0x1a1919191919
  | 26 => 0x1b21201e1a1a
  | 27 => 0x2222221f1b1b
  | 28 => 0x211c1a201e1c
  | 29 => 0x1d1e23231f1e
  | 30 => 0x1c23211d2322
  | 31 => 0x1e1d1b1c201f
  | 32 => 0x1f1f1f211c20
  | 33 => 0x201a1c1b2221
  | 34 => 0x231b1e1a211d
  | 35 => 0x19201d221d23
  | 36 => 0x242526242424
  | 37 => 0x242429252525
  | 38 => 0x242425292629
  | 39 => 0x262929242925
  | 40 => 0x262524262924
  | 41 => 0x252624252526
  | 42 => 0x262925262626
  | 43 => 0x292626292529
  | 44 => 0x292926252425
  | 45 => 0x2728282a2a2a
  | 46 => 0x2a282a272727
  | 47 => 0x2a272a282828
  | 48 => 0x27282828282a
  | 49 => 0x2827272a272b
  | 50 => 0x2727282b2b27
  | 51 => 0x252425262624
  | 52 => 0x292524242429
  | 53 => 0x252629292926
  | 54 => 0x282a2b2a2a28
  | 55 => 0x282b2b282b2b
  | 56 => 0x2a2b2a2b272a
  | 57 => 0x2b2b2727282b
  | 58 => 0x2b2a272b2b28
  | 59 => 0x2b2a2b272a27
  | _ => 0
def round50 : Batch := ⟨6, round50Start,
  0x030706030000, [
  0x0e0f07080c0a,
  0x0c0a04020e03,
  0x0a040f010d0f,
  0x0e050e07060c,
  0x0f0b0a050d08,
  0x00070f01030e,
  0x05040a0e0e07,
  0x030a040d0c06,
  0x0407010a0d02,
  0x020402000800,
  0x06070e030d0a,
  0x0d0e0b08080b,
  0x040f080c0504,
  0x0f090d0d0f08,
  0x01080e0a0401,
  0x020501010e0d,
  0x01010a000f01,
  0x0d0d00090300,
  0x0108020d0701,
  0x05ff08020402,
  0xffff02090eff,
  0xffff00ffffff]⟩
theorem round50Checked : good round50 = true := by decide +kernel
theorem count : round50.count = 6 := by decide +kernel
theorem within23 (i : Fin round50.count) : within (lane round50.start i.val) 23 := by
  have h := round50Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round50 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round50Gaps
#print axioms Fto.Sliced.Construct23Round50Gaps.within23
