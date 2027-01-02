import Fto.Sliced
namespace Fto.Sliced.Cross8
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192
def batch0Start : Rows
  | 0 => 0x0205
  | 1 => 0x0407
  | 2 => 0x0101
  | 3 => 0x0703
  | 4 => 0x0001
  | 5 => 0x0407
  | 6 => 0x0202
  | 7 => 0x0604
  | 8 => 0x0303
  | 9 => 0x0001
  | 10 => 0x0604
  | 11 => 0x0500
  | 12 => 0x0403
  | 13 => 0x0000
  | 14 => 0x0306
  | 15 => 0x0105
  | 16 => 0x0202
  | 17 => 0x0706
  | 18 => 0x0500
  | 19 => 0x0604
  | 20 => 0x0102
  | 21 => 0x0307
  | 22 => 0x0505
  | 23 => 0x0706
  | 24 => 0x1818
  | 25 => 0x1919
  | 26 => 0x2020
  | 27 => 0x2121
  | 28 => 0x1c1c
  | 29 => 0x1d1d
  | 30 => 0x2323
  | 31 => 0x2222
  | 32 => 0x1a1a
  | 33 => 0x1b1b
  | 34 => 0x1f1f
  | 35 => 0x1e1e
  | 36 => 0x2626
  | 37 => 0x2626
  | 38 => 0x2626
  | 39 => 0x2929
  | 40 => 0x2929
  | 41 => 0x2929
  | 42 => 0x2525
  | 43 => 0x2525
  | 44 => 0x2525
  | 45 => 0x2727
  | 46 => 0x2727
  | 47 => 0x2727
  | 48 => 0x2828
  | 49 => 0x2828
  | 50 => 0x2828
  | 51 => 0x2424
  | 52 => 0x2424
  | 53 => 0x2424
  | 54 => 0x2b2b
  | 55 => 0x2b2b
  | 56 => 0x2b2b
  | 57 => 0x2a2a
  | 58 => 0x2a2a
  | 59 => 0x2a2a
  | _ => 0
def batch0 : Batch := ⟨2, batch0Start,
  0x0306, [
  0x0a0a,
  0x090d,
  0x0a0a,
  0x0105,
  0x0a06,
  0x0907,
  0x0309,
  0x0407,
  0x0005,
  0x0a00,
  0x0904,
  0x0301,
  0x0703,
  0x0208,
  0x0c05,
  0x090a,
  0x0e0b,
  0x0d06,
  0x0704,
  0x080b,
  0x0906,
  0x0a03]⟩
theorem batch0Checked : good batch0 = true := by decide +kernel
theorem bound0 (i : Fin batch0.count) :
    within (lane batch0.start i.val) 23 := by
  have h := batch0Checked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound batch0 h.2 i) (by decide +kernel)
end Fto.Sliced.Cross8
#print axioms Fto.Sliced.Cross8.bound0
