import Fto.Sliced
namespace Fto.Sliced.Construct23Round43Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round43Start : Rows
  | 0 => 0x050202
  | 1 => 0x070607
  | 2 => 0x010005
  | 3 => 0x030406
  | 4 => 0x050501
  | 5 => 0x030707
  | 6 => 0x000102
  | 7 => 0x060304
  | 8 => 0x070706
  | 9 => 0x020205
  | 10 => 0x040403
  | 11 => 0x010100
  | 12 => 0x030606
  | 13 => 0x010500
  | 14 => 0x040304
  | 15 => 0x000002
  | 16 => 0x000205
  | 17 => 0x040707
  | 18 => 0x020501
  | 19 => 0x060603
  | 20 => 0x050101
  | 21 => 0x060404
  | 22 => 0x020000
  | 23 => 0x070303
  | 24 => 0x181818
  | 25 => 0x1c1a1a
  | 26 => 0x1a1e1b
  | 27 => 0x1f2122
  | 28 => 0x1d231e
  | 29 => 0x1b1c19
  | 30 => 0x231923
  | 31 => 0x1e1f1f
  | 32 => 0x201b21
  | 33 => 0x22201c
  | 34 => 0x19221d
  | 35 => 0x211d20
  | 36 => 0x252526
  | 37 => 0x252626
  | 38 => 0x252929
  | 39 => 0x292629
  | 40 => 0x292425
  | 41 => 0x292625
  | 42 => 0x262926
  | 43 => 0x262925
  | 44 => 0x262424
  | 45 => 0x2b272a
  | 46 => 0x282b2b
  | 47 => 0x282727
  | 48 => 0x272828
  | 49 => 0x282827
  | 50 => 0x2a2b2a
  | 51 => 0x242424
  | 52 => 0x242529
  | 53 => 0x242524
  | 54 => 0x2a2b2b
  | 55 => 0x2b2a27
  | 56 => 0x2a2a28
  | 57 => 0x272a2b
  | 58 => 0x272728
  | 59 => 0x2b282a
  | _ => 0
def round43 : Batch := ⟨3, round43Start,
  0x040104, [
  0x030100,
  0x040702,
  0x080506,
  0x0f0408,
  0x050605,
  0x010107,
  0x080d0e,
  0x050800,
  0x080107,
  0x090509,
  0x050705,
  0x070303,
  0x0c0f0e,
  0x0b0d05,
  0x020301,
  0x000d0c,
  0x0d0300,
  0x000d04,
  0x0a0807,
  0x090106,
  0x0d000b,
  0x0a0907,
  0xff0204]⟩
theorem round43Checked : good round43 = true := by decide +kernel
theorem count : round43.count = 3 := by decide +kernel
theorem within23 (i : Fin round43.count) : within (lane round43.start i.val) 23 := by
  have h := round43Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round43 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round43Gaps
#print axioms Fto.Sliced.Construct23Round43Gaps.within23
