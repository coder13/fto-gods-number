import Fto.Sliced
namespace Fto.Sliced.Construct23Round189Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round189Start : Rows
  | 0 => 0x0000000200
  | 1 => 0x0404040604
  | 2 => 0x0202020002
  | 3 => 0x0606060406
  | 4 => 0x0505010202
  | 5 => 0x0306040707
  | 6 => 0x0002000505
  | 7 => 0x0607030606
  | 8 => 0x0303030407
  | 9 => 0x0501050102
  | 10 => 0x0704070704
  | 11 => 0x0100010201
  | 12 => 0x0403070404
  | 13 => 0x0005050000
  | 14 => 0x0307060303
  | 15 => 0x0101020101
  | 16 => 0x0201020501
  | 17 => 0x0407040703
  | 18 => 0x0102010105
  | 19 => 0x0704070307
  | 20 => 0x0200050500
  | 21 => 0x0706030306
  | 22 => 0x0505000005
  | 23 => 0x0603060603
  | 24 => 0x1818181818
  | 25 => 0x1919191919
  | 26 => 0x1a1a1a1a1a
  | 27 => 0x1b1b1b1b1b
  | 28 => 0x1e1e1e1c1c
  | 29 => 0x231f1f1e1e
  | 30 => 0x2020202222
  | 31 => 0x1d23232323
  | 32 => 0x1c1c1c2020
  | 33 => 0x2121212121
  | 34 => 0x2222221f1f
  | 35 => 0x1f1d1d1d1d
  | 36 => 0x2526252926
  | 37 => 0x2925242425
  | 38 => 0x2526242526
  | 39 => 0x2424262529
  | 40 => 0x2626262924
  | 41 => 0x2425292625
  | 42 => 0x2924292524
  | 43 => 0x2429242429
  | 44 => 0x2624262925
  | 45 => 0x2727272b2b
  | 46 => 0x2727272b2b
  | 47 => 0x2727272727
  | 48 => 0x2828282828
  | 49 => 0x2828282828
  | 50 => 0x2828282828
  | 51 => 0x2925292624
  | 52 => 0x2629252426
  | 53 => 0x2529252629
  | 54 => 0x2a2a2a2a2a
  | 55 => 0x2a2a2a2727
  | 56 => 0x2a2a2a2727
  | 57 => 0x2b2b2b2a2a
  | 58 => 0x2b2b2b2b2b
  | 59 => 0x2b2b2b2a2a
  | _ => 0
def round189 : Batch := ⟨5, round189Start,
  0x0000000000, [
  0x030f0b0d05,
  0x0606060702,
  0x0a0d0a090c,
  0x080a080a0f,
  0x0d080d0d0d,
  0x0703070304,
  0x0c0f0c0c03,
  0x0606060705,
  0x0407040407,
  0x0f0b0f0b0a,
  0x0e0e0e0f0c,
  0x050005050d,
  0x000200020b,
  0x020502010d,
  0x0606060706,
  0x0c0b0c0b0b,
  0x0f060f070c,
  0x0c0f0c0c03,
  0x070e070f06,
  0x0c0f0c0c0c,
  0x0f060f070b,
  0x060f060c06]⟩
theorem round189Checked : good round189 = true := by decide +kernel
theorem count : round189.count = 5 := by decide +kernel
theorem within23 (i : Fin round189.count) : within (lane round189.start i.val) 23 := by
  have h := round189Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round189 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round189Gaps
#print axioms Fto.Sliced.Construct23Round189Gaps.within23
