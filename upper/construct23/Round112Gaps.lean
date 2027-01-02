import Fto.Sliced
namespace Fto.Sliced.Construct23Round112Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round112Start : Rows
  | 0 => 0x020100
  | 1 => 0x070406
  | 2 => 0x050005
  | 3 => 0x060303
  | 4 => 0x000501
  | 5 => 0x030303
  | 6 => 0x010005
  | 7 => 0x040607
  | 8 => 0x030303
  | 9 => 0x000501
  | 10 => 0x060704
  | 11 => 0x050100
  | 12 => 0x040606
  | 13 => 0x010202
  | 14 => 0x070707
  | 15 => 0x020505
  | 16 => 0x010202
  | 17 => 0x030404
  | 18 => 0x050101
  | 19 => 0x070707
  | 20 => 0x020202
  | 21 => 0x060606
  | 22 => 0x000000
  | 23 => 0x040404
  | 24 => 0x181818
  | 25 => 0x191919
  | 26 => 0x1a1a1a
  | 27 => 0x1b1b1b
  | 28 => 0x1e1e1e
  | 29 => 0x232323
  | 30 => 0x202020
  | 31 => 0x1d1d1d
  | 32 => 0x1c1c1c
  | 33 => 0x212121
  | 34 => 0x222222
  | 35 => 0x1f1f1f
  | 36 => 0x242424
  | 37 => 0x252525
  | 38 => 0x252525
  | 39 => 0x292929
  | 40 => 0x242424
  | 41 => 0x292929
  | 42 => 0x262626
  | 43 => 0x292929
  | 44 => 0x252525
  | 45 => 0x2a2a2a
  | 46 => 0x2b2b2b
  | 47 => 0x282828
  | 48 => 0x272727
  | 49 => 0x2b2b2b
  | 50 => 0x2a2a2a
  | 51 => 0x262626
  | 52 => 0x242424
  | 53 => 0x262626
  | 54 => 0x2b2b2b
  | 55 => 0x272727
  | 56 => 0x282828
  | 57 => 0x272727
  | 58 => 0x2a2a2a
  | 59 => 0x282828
  | _ => 0
def round112 : Batch := ⟨3, round112Start,
  0x000000, [
  0x0f080f,
  0x050f05,
  0x0a010d,
  0x0d000a,
  0x04090d,
  0x0f0c02,
  0x0b0e05,
  0x0a070c,
  0x08050e,
  0x02080b,
  0x090a05,
  0x000d0c,
  0x01000a,
  0x030308,
  0x070902,
  0x0c020d,
  0x030100,
  0x090b04,
  0x0d0f03,
  0x020606,
  0x0d0404,
  0x010303,
  0x0dffff]⟩
theorem round112Checked : good round112 = true := by decide +kernel
theorem count : round112.count = 3 := by decide +kernel
theorem within23 (i : Fin round112.count) : within (lane round112.start i.val) 23 := by
  have h := round112Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round112 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round112Gaps
#print axioms Fto.Sliced.Construct23Round112Gaps.within23
