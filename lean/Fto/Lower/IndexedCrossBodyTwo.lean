import Fto.Sliced
namespace Fto.Sliced.IndexedCrossBodyTwo
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def batch0Start : Rows
  | 0 => 0x0101
  | 1 => 0x0303
  | 2 => 0x0505
  | 3 => 0x0707
  | 4 => 0x0000
  | 5 => 0x0303
  | 6 => 0x0101
  | 7 => 0x0404
  | 8 => 0x0604
  | 9 => 0x0202
  | 10 => 0x0706
  | 11 => 0x0500
  | 12 => 0x0606
  | 13 => 0x0002
  | 14 => 0x0407
  | 15 => 0x0205
  | 16 => 0x0105
  | 17 => 0x0703
  | 18 => 0x0200
  | 19 => 0x0406
  | 20 => 0x0502
  | 21 => 0x0304
  | 22 => 0x0001
  | 23 => 0x0607
  | 24 => 0x1818
  | 25 => 0x1a1a
  | 26 => 0x1c1c
  | 27 => 0x2020
  | 28 => 0x2222
  | 29 => 0x2121
  | 30 => 0x1b1b
  | 31 => 0x1e1e
  | 32 => 0x1919
  | 33 => 0x1f1f
  | 34 => 0x2323
  | 35 => 0x1d1d
  | 36 => 0x2626
  | 37 => 0x2929
  | 38 => 0x2626
  | 39 => 0x2424
  | 40 => 0x2525
  | 41 => 0x2626
  | 42 => 0x2525
  | 43 => 0x2424
  | 44 => 0x2929
  | 45 => 0x2a2a
  | 46 => 0x2828
  | 47 => 0x2a2a
  | 48 => 0x2a2a
  | 49 => 0x2828
  | 50 => 0x2828
  | 51 => 0x2424
  | 52 => 0x2929
  | 53 => 0x2525
  | 54 => 0x2727
  | 55 => 0x2b2b
  | 56 => 0x2727
  | 57 => 0x2727
  | 58 => 0x2b2b
  | 59 => 0x2b2b
  | _ => 0
def batch0 : Batch := ⟨2, batch0Start,
  0x0202, [
  0x0202,
  0x040b,
  0x0a05,
  0x0708,
  0x0901,
  0x0f02,
  0x0007,
  0x0e02,
  0x0905,
  0x0c06,
  0x010b,
  0x0e0e,
  0x0b0a,
  0x0907,
  0x020b,
  0x0106,
  0x030d,
  0x020f,
  0x0904,
  0x0803,
  0x0507,
  0x080c,
  0x0903]⟩
theorem batch0Checked : good batch0 = true := by decide +kernel
theorem bound0 (i : Fin batch0.count) :
    within (lane batch0.start i.val) 23 := by
  have h := batch0Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound batch0 h.2 i) (by decide +kernel)
end Fto.Sliced.IndexedCrossBodyTwo
#print axioms Fto.Sliced.IndexedCrossBodyTwo.bound0
