import Fto.Sliced
namespace Fto.Sliced.Construct23RoundSixGaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def roundSixStart : Rows
  | 0 => 0x020001010501
  | 1 => 0x040607030703
  | 2 => 0x010502050105
  | 3 => 0x070304070307
  | 4 => 0x000005050505
  | 5 => 0x030303030606
  | 6 => 0x010100000202
  | 7 => 0x040406060707
  | 8 => 0x060703040404
  | 9 => 0x000101010101
  | 10 => 0x040304070707
  | 11 => 0x020500020202
  | 12 => 0x060607070303
  | 13 => 0x020205050101
  | 14 => 0x070706060404
  | 15 => 0x050502020000
  | 16 => 0x050201010000
  | 17 => 0x070603040606
  | 18 => 0x010005000505
  | 19 => 0x030407030303
  | 20 => 0x050100000002
  | 21 => 0x030704040406
  | 22 => 0x000202020200
  | 23 => 0x060406060604
  | 24 => 0x181818181818
  | 25 => 0x1a1a1a1a1919
  | 26 => 0x21211e1e1e1e
  | 27 => 0x1e1e21211f1f
  | 28 => 0x19191f1f1a1a
  | 29 => 0x1c1c20202121
  | 30 => 0x1f1f22222222
  | 31 => 0x1b1b1d1d1d1d
  | 32 => 0x202023231c1c
  | 33 => 0x232319192323
  | 34 => 0x1d1d1c1c2020
  | 35 => 0x22221b1b1b1b
  | 36 => 0x262629292424
  | 37 => 0x262625252424
  | 38 => 0x292929292525
  | 39 => 0x242426262626
  | 40 => 0x242426262424
  | 41 => 0x242425252929
  | 42 => 0x252524242626
  | 43 => 0x262629292929
  | 44 => 0x252526262525
  | 45 => 0x28282b2b2727
  | 46 => 0x2b2b28282828
  | 47 => 0x2a2a27272727
  | 48 => 0x2b2b28282828
  | 49 => 0x28282a2a2828
  | 50 => 0x272728282727
  | 51 => 0x252525252929
  | 52 => 0x292924242525
  | 53 => 0x292924242626
  | 54 => 0x28282a2a2a2a
  | 55 => 0x2a2a2b2b2a2a
  | 56 => 0x27272b2b2b2b
  | 57 => 0x272727272a2a
  | 58 => 0x2a2a27272b2b
  | 59 => 0x2b2b2a2a2b2b
  | _ => 0
def roundSix : Batch := ⟨6, roundSixStart,
  0x080802080308, [
  0x0d030f060e05,
  0x0e08080d0509,
  0x040b0a080f04,
  0x000904060d09,
  0x01030a0f0208,
  0x0f07030d0b0d,
  0x0b050f0b040c,
  0x050a050c0f06,
  0x0b0d07000307,
  0x0800040d090d,
  0x0b0200030f09,
  0x070f02010200,
  0x090b0b06030a,
  0x030e0f0b0600,
  0x0c0a05050a0b,
  0x0d0001020f00,
  0x020a080f060d,
  0x0000060a0301,
  0x01050c090f00,
  0x0a080b0d040a,
  0x01090f020b08,
  0x02ff03080e05,
  0x09ff0f09040a]⟩
theorem roundSixChecked : good roundSix = true := by decide +kernel
theorem count : roundSix.count = 6 := by decide +kernel
theorem within23 (i : Fin roundSix.count) : within (lane roundSix.start i.val) 23 := by
  have h := roundSixChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound roundSix h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23RoundSixGaps
#print axioms Fto.Sliced.Construct23RoundSixGaps.within23
