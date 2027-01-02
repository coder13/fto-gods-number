import Fto.Sliced
namespace Fto.Sliced.Construct23RoundFourGaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def roundFourStart : Rows
  | 0 => 0x0205050502
  | 1 => 0x0407070706
  | 2 => 0x0101010100
  | 3 => 0x0703030304
  | 4 => 0x0502050005
  | 5 => 0x0704060306
  | 6 => 0x0101020102
  | 7 => 0x0307070407
  | 8 => 0x0404060407
  | 9 => 0x0202050202
  | 10 => 0x0606030604
  | 11 => 0x0000000001
  | 12 => 0x0403070603
  | 13 => 0x0001020205
  | 14 => 0x0304040707
  | 15 => 0x0100010501
  | 16 => 0x0200000000
  | 17 => 0x0706030606
  | 18 => 0x0505010505
  | 19 => 0x0603040303
  | 20 => 0x0005020201
  | 21 => 0x0606060404
  | 22 => 0x0502000100
  | 23 => 0x0307040703
  | 24 => 0x1818181818
  | 25 => 0x1919191919
  | 26 => 0x201e1e1e1a
  | 27 => 0x221f1f1f1b
  | 28 => 0x1c1a1a1a1c
  | 29 => 0x1f211d1b1e
  | 30 => 0x2122222222
  | 31 => 0x1d1d1c211f
  | 32 => 0x1a1c231c20
  | 33 => 0x1e231b2321
  | 34 => 0x1b2020201d
  | 35 => 0x231b211d23
  | 36 => 0x2524242424
  | 37 => 0x2524242925
  | 38 => 0x2926252929
  | 39 => 0x2529262525
  | 40 => 0x2429292924
  | 41 => 0x2429252426
  | 42 => 0x2626262626
  | 43 => 0x2625252529
  | 44 => 0x2625242525
  | 45 => 0x27272b282b
  | 46 => 0x272827272b
  | 47 => 0x27272b2727
  | 48 => 0x2b28282828
  | 49 => 0x2a28282828
  | 50 => 0x2827272728
  | 51 => 0x2924292424
  | 52 => 0x2425292629
  | 53 => 0x2926262626
  | 54 => 0x282a2a2a2a
  | 55 => 0x2b2a2a2a27
  | 56 => 0x2a2b2b2b27
  | 57 => 0x2a2a2a2a2a
  | 58 => 0x282b282b2b
  | 59 => 0x2b2b272b2a
  | _ => 0
def roundFour : Batch := ⟨5, roundFourStart,
  0x0b07030300, [
  0x05070e060c,
  0x0c0b0c0509,
  0x02080a070a,
  0x0d03060d08,
  0x06070b020b,
  0x0802000f07,
  0x04090f0603,
  0x0903020300,
  0x02060f0606,
  0x010103040f,
  0x0d000e090e,
  0x060c070b02,
  0x0f0e060501,
  0x0e0d0a0f0d,
  0x0a07030d06,
  0x080900030f,
  0x090a0f0603,
  0x030006070c,
  0x0c0d030403,
  0x0f0207030c,
  0x0e08040c0e,
  0x04050e0e07,
  0x0e08030c03]⟩
theorem roundFourChecked : good roundFour = true := by decide +kernel
theorem count : roundFour.count = 5 := by decide +kernel
theorem within23 (i : Fin roundFour.count) : within (lane roundFour.start i.val) 23 := by
  have h := roundFourChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound roundFour h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23RoundFourGaps
#print axioms Fto.Sliced.Construct23RoundFourGaps.within23
