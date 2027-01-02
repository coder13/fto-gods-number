import Fto.Sliced
namespace Fto.Sliced.Body6576Bridge
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def batch0Start : Rows
  | 0 => 0x01050500
  | 1 => 0x03030604
  | 2 => 0x05000202
  | 3 => 0x07060706
  | 4 => 0x02000201
  | 5 => 0x07040607
  | 6 => 0x05020002
  | 7 => 0x06060404
  | 8 => 0x06070606
  | 9 => 0x05010502
  | 10 => 0x03030307
  | 11 => 0x00050005
  | 12 => 0x04040704
  | 13 => 0x00010200
  | 14 => 0x03070403
  | 15 => 0x01020101
  | 16 => 0x00010000
  | 17 => 0x04040306
  | 18 => 0x02000105
  | 19 => 0x06030403
  | 20 => 0x01050505
  | 21 => 0x07060707
  | 22 => 0x02020101
  | 23 => 0x04070303
  | 24 => 0x18181818
  | 25 => 0x1a1a1a1a
  | 26 => 0x1c1c1c1c
  | 27 => 0x20202020
  | 28 => 0x22222222
  | 29 => 0x21212121
  | 30 => 0x1b1b1b1b
  | 31 => 0x1e1e1e1e
  | 32 => 0x19191919
  | 33 => 0x1f1f1f1f
  | 34 => 0x23232323
  | 35 => 0x1d1d1d1d
  | 36 => 0x26262626
  | 37 => 0x29292929
  | 38 => 0x26262626
  | 39 => 0x24242424
  | 40 => 0x25252525
  | 41 => 0x26262626
  | 42 => 0x25252525
  | 43 => 0x24242424
  | 44 => 0x29292929
  | 45 => 0x2a2a2a2a
  | 46 => 0x28282828
  | 47 => 0x2a2a2a2a
  | 48 => 0x2a2a2a2a
  | 49 => 0x28282828
  | 50 => 0x28282828
  | 51 => 0x24242424
  | 52 => 0x29292929
  | 53 => 0x25252525
  | 54 => 0x27272727
  | 55 => 0x2b2b2b2b
  | 56 => 0x27272727
  | 57 => 0x27272727
  | 58 => 0x2b2b2b2b
  | 59 => 0x2b2b2b2b
  | _ => 0
def batch0 : Batch := ⟨4, batch0Start,
  0x02020a0a, [
  0x0202090a,
  0x04040d0f,
  0x02020904,
  0x07070b01,
  0x0809070c,
  0x090f0507,
  0x0f01000b,
  0x080d060d,
  0x09010c08,
  0x02020904,
  0x0e050a01,
  0x0c00010d,
  0x0e0e0006,
  0x090c020c,
  0x000e0d02,
  0x0d010301,
  0x0a0d0505,
  0x0d0a0000,
  0xff010505,
  0xff050a01,
  0xff080905,
  0xff05ff02,
  0xff08ffff]⟩
theorem batch0Checked : good batch0 = true := by decide +kernel
theorem bound0 (i : Fin batch0.count) :
    within (lane batch0.start i.val) 23 := by
  have h := batch0Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound batch0 h.2 i) (by decide +kernel)
end Fto.Sliced.Body6576Bridge
#print axioms Fto.Sliced.Body6576Bridge.bound0
