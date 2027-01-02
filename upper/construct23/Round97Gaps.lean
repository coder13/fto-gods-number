import Fto.Sliced
namespace Fto.Sliced.Construct23Round97Gaps
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def round97Start : Rows
  | 0 => 0x0505050500
  | 1 => 0x0707070303
  | 2 => 0x0101010001
  | 3 => 0x0303030604
  | 4 => 0x0502010201
  | 5 => 0x0607070603
  | 6 => 0x0205020005
  | 7 => 0x0706040407
  | 8 => 0x0306040406
  | 9 => 0x0105000100
  | 10 => 0x0403030704
  | 11 => 0x0000010202
  | 12 => 0x0406060307
  | 13 => 0x0200020102
  | 14 => 0x0604070404
  | 15 => 0x0002050001
  | 16 => 0x0502000505
  | 17 => 0x0304060703
  | 18 => 0x0001050100
  | 19 => 0x0607030306
  | 20 => 0x0100000505
  | 21 => 0x0703040606
  | 22 => 0x0201020202
  | 23 => 0x0404060707
  | 24 => 0x1818181818
  | 25 => 0x1919191919
  | 26 => 0x1a1a1a1a1a
  | 27 => 0x1b1b1b1b1b
  | 28 => 0x1c1c1c1c1c
  | 29 => 0x1e1e1e1e1e
  | 30 => 0x2222222222
  | 31 => 0x1f1f1f1f1f
  | 32 => 0x2020202020
  | 33 => 0x2121212121
  | 34 => 0x1d1d1d1d1d
  | 35 => 0x2323232323
  | 36 => 0x2525252525
  | 37 => 0x2929292929
  | 38 => 0x2626262626
  | 39 => 0x2424242424
  | 40 => 0x2626262626
  | 41 => 0x2929292929
  | 42 => 0x2929292929
  | 43 => 0x2525252525
  | 44 => 0x2424242424
  | 45 => 0x2b2b2b2b2b
  | 46 => 0x2b2b2b2b2b
  | 47 => 0x2727272727
  | 48 => 0x2828282828
  | 49 => 0x2b2b2b2b2b
  | 50 => 0x2828282828
  | 51 => 0x2525252525
  | 52 => 0x2626262626
  | 53 => 0x2424242424
  | 54 => 0x2a2a2a2a2a
  | 55 => 0x2727272727
  | 56 => 0x2a2a2a2a2a
  | 57 => 0x2a2a2a2a2a
  | 58 => 0x2828282828
  | 59 => 0x2727272727
  | _ => 0
def round97 : Batch := ⟨5, round97Start,
  0x0b06000000, [
  0x0a0c070d0d,
  0x08020d0100,
  0x0103020205,
  0x0704070502,
  0x0902030809,
  0x0704040d0a,
  0x04000d0e0f,
  0x06050e0b0c,
  0x010f030403,
  0x00040f0b0c,
  0x0602010607,
  0x0707090b0c,
  0x0405080c0b,
  0x0a02030001,
  0x01070f0a0d,
  0x080e0c0d0a,
  0x070d090304,
  0x0b03070f0e,
  0x0706060b0c,
  0x0400050706,
  0x01020a0100,
  0x040d0f0502,
  0x06070d0100]⟩
theorem round97Checked : good round97 = true := by decide +kernel
theorem count : round97.count = 5 := by decide +kernel
theorem within23 (i : Fin round97.count) : within (lane round97.start i.val) 23 := by
  have h := round97Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound round97 h.2 i) (by decide +kernel)
end Fto.Sliced.Construct23Round97Gaps
#print axioms Fto.Sliced.Construct23Round97Gaps.within23
