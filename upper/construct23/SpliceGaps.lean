import Fto.Sliced
namespace Fto.Sliced.Construct23SpliceGaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def spliceStart : Rows
  | 0 => 0x0501
  | 1 => 0x0703
  | 2 => 0x0105
  | 3 => 0x0307
  | 4 => 0x0502
  | 5 => 0x0607
  | 6 => 0x0205
  | 7 => 0x0706
  | 8 => 0x0704
  | 9 => 0x0202
  | 10 => 0x0406
  | 11 => 0x0100
  | 12 => 0x0304
  | 13 => 0x0100
  | 14 => 0x0403
  | 15 => 0x0001
  | 16 => 0x0002
  | 17 => 0x0604
  | 18 => 0x0501
  | 19 => 0x0307
  | 20 => 0x0205
  | 21 => 0x0603
  | 22 => 0x0000
  | 23 => 0x0406
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x1a1a
  | 27 => 0x1b1b
  | 28 => 0x1e1e
  | 29 => 0x231f
  | 30 => 0x2020
  | 31 => 0x1d23
  | 32 => 0x1c1c
  | 33 => 0x2121
  | 34 => 0x2222
  | 35 => 0x1f1d
  | 36 => 0x2424
  | 37 => 0x2526
  | 38 => 0x2529
  | 39 => 0x2924
  | 40 => 0x2429
  | 41 => 0x2924
  | 42 => 0x2626
  | 43 => 0x2925
  | 44 => 0x2525
  | 45 => 0x282a
  | 46 => 0x282a
  | 47 => 0x282a
  | 48 => 0x272b
  | 49 => 0x272b
  | 50 => 0x272b
  | 51 => 0x2625
  | 52 => 0x2429
  | 53 => 0x2626
  | 54 => 0x2b27
  | 55 => 0x2b27
  | 56 => 0x2b27
  | 57 => 0x2a28
  | 58 => 0x2a28
  | 59 => 0x2a28
  | _ => 0
def splice : Batch := ⟨2, spliceStart,
  0x0000, [
  0x0e03,
  0x0a06,
  0x0d00,
  0x0205,
  0x0408,
  0x020c,
  0x0008,
  0x050a,
  0x0a0d,
  0x0800,
  0x0c02,
  0x0604,
  0x0f0e,
  0x0303,
  0x000f,
  0x050a,
  0x090d,
  0x0001,
  0x050a,
  0x010d,
  0x0009,
  0x050a,
  0xff0d]⟩
theorem spliceChecked : good splice = true := by decide +kernel
theorem count : splice.count = 2 := by decide +kernel
theorem within23 (i : Fin splice.count) : within (lane splice.start i.val) 23 := by
  have h := spliceChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound splice h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23SpliceGaps
#print axioms Fto.Sliced.Construct23SpliceGaps.within23
