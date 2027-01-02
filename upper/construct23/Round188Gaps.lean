import Fto.Sliced
namespace Fto.Sliced.Construct23Round188Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round188Start : Rows
  | 0 => 0x00000002
  | 1 => 0x04040406
  | 2 => 0x02020200
  | 3 => 0x06060604
  | 4 => 0x05020502
  | 5 => 0x06070607
  | 6 => 0x02050205
  | 7 => 0x07060706
  | 8 => 0x04070404
  | 9 => 0x01020101
  | 10 => 0x07040707
  | 11 => 0x02010202
  | 12 => 0x03030606
  | 13 => 0x01000505
  | 14 => 0x04060303
  | 15 => 0x00050000
  | 16 => 0x01000100
  | 17 => 0x03030403
  | 18 => 0x05010001
  | 19 => 0x07040304
  | 20 => 0x05010105
  | 21 => 0x03030307
  | 22 => 0x00050501
  | 23 => 0x06070703
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1c1c1c1c
  | 29 => 0x1e1e1e1e
  | 30 => 0x22222222
  | 31 => 0x231d1d1d
  | 32 => 0x20202020
  | 33 => 0x21212121
  | 34 => 0x1f232323
  | 35 => 0x1d1f1f1f
  | 36 => 0x25292625
  | 37 => 0x26242629
  | 38 => 0x24262924
  | 39 => 0x26252624
  | 40 => 0x26292426
  | 41 => 0x29242526
  | 42 => 0x29252429
  | 43 => 0x25242925
  | 44 => 0x24292524
  | 45 => 0x2b2b2b2b
  | 46 => 0x2b2b2b2b
  | 47 => 0x27272727
  | 48 => 0x28282828
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x25262425
  | 52 => 0x29262529
  | 53 => 0x24252926
  | 54 => 0x2a2a2a2a
  | 55 => 0x27272727
  | 56 => 0x27272727
  | 57 => 0x2a2a2a2a
  | 58 => 0x2b2b2b2b
  | 59 => 0x2a2a2a2a
  | _ => 0
def round188 : Batch := ⟨4, round188Start,
  0x00000000, [
  0x0d0d0d0a,
  0x040e0c04,
  0x08000106,
  0x0a020205,
  0x0905000c,
  0x030b0b0b,
  0x0e04070d,
  0x040e0c0e,
  0x060c0f02,
  0x0b030304,
  0x0c060405,
  0x010d0803,
  0x020a0a05,
  0x0008090f,
  0x040e0c03,
  0x0e040304,
  0x0b030c0b,
  0x0e04070f,
  0x030b0404,
  0x0e040703,
  0x0b030c0f,
  0x040e07ff]⟩
theorem round188Checked : good round188 = true := by decide +kernel
theorem count : round188.count = 4 := by decide +kernel
theorem within23 (i : Fin round188.count) : within (lane round188.start i.val) 23 := by
  have h := round188Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round188 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round188Gaps
#print axioms Fto.Sliced.Construct23Round188Gaps.within23
