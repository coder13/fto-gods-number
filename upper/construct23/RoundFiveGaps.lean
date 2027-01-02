import Fto.Sliced
namespace Fto.Sliced.Construct23RoundFiveGaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def roundFiveStart : Rows
  | 0 => 0x050205
  | 1 => 0x070607
  | 2 => 0x010001
  | 3 => 0x030403
  | 4 => 0x010102
  | 5 => 0x070307
  | 6 => 0x020505
  | 7 => 0x040706
  | 8 => 0x030706
  | 9 => 0x000205
  | 10 => 0x060403
  | 11 => 0x050100
  | 12 => 0x030304
  | 13 => 0x010102
  | 14 => 0x040406
  | 15 => 0x000000
  | 16 => 0x050501
  | 17 => 0x060307
  | 18 => 0x020002
  | 19 => 0x070604
  | 20 => 0x000500
  | 21 => 0x040603
  | 22 => 0x020201
  | 23 => 0x060704
  | 24 => 0x181818
  | 25 => 0x1a1919
  | 26 => 0x1e1a1a
  | 27 => 0x201b1b
  | 28 => 0x1f1c1c
  | 29 => 0x21201e
  | 30 => 0x232122
  | 31 => 0x1d1e1f
  | 32 => 0x222320
  | 33 => 0x192221
  | 34 => 0x1c1d1d
  | 35 => 0x1b1f23
  | 36 => 0x262425
  | 37 => 0x242925
  | 38 => 0x252525
  | 39 => 0x292924
  | 40 => 0x242924
  | 41 => 0x292524
  | 42 => 0x262629
  | 43 => 0x262429
  | 44 => 0x292429
  | 45 => 0x272b2b
  | 46 => 0x282b2b
  | 47 => 0x272727
  | 48 => 0x282828
  | 49 => 0x282a28
  | 50 => 0x2a2a28
  | 51 => 0x242626
  | 52 => 0x252626
  | 53 => 0x252526
  | 54 => 0x2a2a2a
  | 55 => 0x2b2727
  | 56 => 0x2b2b27
  | 57 => 0x27282a
  | 58 => 0x2b272b
  | 59 => 0x2a282a
  | _ => 0
def roundFive : Batch := ⟨3, roundFiveStart,
  0x0a0000, [
  0x0e0908,
  0x070b01,
  0x060d04,
  0x050b03,
  0x09070c,
  0x0c000a,
  0x07020c,
  0x0d000f,
  0x030d0b,
  0x050e04,
  0x030307,
  0x060502,
  0x0a0209,
  0x070300,
  0x08010d,
  0x0a030f,
  0x04020b,
  0x060806,
  0x070a0f,
  0x06080b,
  0x0c010e,
  0x0f020f,
  0x040d0b]⟩
theorem roundFiveChecked : good roundFive = true := by decide +kernel
theorem count : roundFive.count = 3 := by decide +kernel
theorem within23 (i : Fin roundFive.count) : within (lane roundFive.start i.val) 23 := by
  have h := roundFiveChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound roundFive h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23RoundFiveGaps
#print axioms Fto.Sliced.Construct23RoundFiveGaps.within23
