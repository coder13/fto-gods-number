import Fto.Sliced
namespace Fto.Sliced.Construct23SingletonGaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def singleStart : Rows
  | 0 => 0x0002
  | 1 => 0x0406
  | 2 => 0x0200
  | 3 => 0x0604
  | 4 => 0x0102
  | 5 => 0x0407
  | 6 => 0x0005
  | 7 => 0x0306
  | 8 => 0x0306
  | 9 => 0x0005
  | 10 => 0x0603
  | 11 => 0x0500
  | 12 => 0x0703
  | 13 => 0x0101
  | 14 => 0x0304
  | 15 => 0x0500
  | 16 => 0x0202
  | 17 => 0x0404
  | 18 => 0x0101
  | 19 => 0x0707
  | 20 => 0x0505
  | 21 => 0x0607
  | 22 => 0x0201
  | 23 => 0x0703
  | 24 => 0x1818
  | 25 => 0x1a19
  | 26 => 0x211a
  | 27 => 0x1e1b
  | 28 => 0x1f1e
  | 29 => 0x1d20
  | 30 => 0x1b23
  | 31 => 0x221d
  | 32 => 0x191c
  | 33 => 0x2322
  | 34 => 0x2021
  | 35 => 0x1c1f
  | 36 => 0x2524
  | 37 => 0x2429
  | 38 => 0x2425
  | 39 => 0x2625
  | 40 => 0x2626
  | 41 => 0x2529
  | 42 => 0x2926
  | 43 => 0x2525
  | 44 => 0x2929
  | 45 => 0x2a2b
  | 46 => 0x272b
  | 47 => 0x2b27
  | 48 => 0x2b28
  | 49 => 0x282a
  | 50 => 0x272a
  | 51 => 0x2624
  | 52 => 0x2426
  | 53 => 0x2924
  | 54 => 0x282a
  | 55 => 0x2a28
  | 56 => 0x2b28
  | 57 => 0x2827
  | 58 => 0x272b
  | 59 => 0x2a27
  | _ => 0
def single : Batch := ⟨2, singleStart,
  0x0800, [
  0x0e05,
  0x0407,
  0x0e01,
  0x0202,
  0x010c,
  0x0a07,
  0x0006,
  0x0e00,
  0x010c,
  0x000e,
  0x0a0f,
  0x0c03,
  0x0e0f,
  0x0301,
  0x0e05,
  0x0f0f,
  0x0903,
  0x0b06,
  0x0e04,
  0x0c0e,
  0x0304,
  0x0f0b,
  0x06ff]⟩
theorem singleChecked : good single = true := by decide +kernel
theorem count : single.count = 2 := by decide +kernel
theorem within23 (i : Fin single.count) : within (lane single.start i.val) 23 := by
  have h := singleChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound single h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23SingletonGaps
#print axioms Fto.Sliced.Construct23SingletonGaps.within23
