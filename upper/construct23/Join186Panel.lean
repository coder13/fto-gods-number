import Fto.Sliced
namespace Fto.Join186Panel
open Sliced
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def cells : Rows
  | 0 => 0x0502
  | 1 => 0x0306
  | 2 => 0x0000
  | 3 => 0x0604
  | 4 => 0x0101
  | 5 => 0x0304
  | 6 => 0x0500
  | 7 => 0x0703
  | 8 => 0x0707
  | 9 => 0x0505
  | 10 => 0x0606
  | 11 => 0x0202
  | 12 => 0x0603
  | 13 => 0x0000
  | 14 => 0x0406
  | 15 => 0x0205
  | 16 => 0x0202
  | 17 => 0x0404
  | 18 => 0x0101
  | 19 => 0x0707
  | 20 => 0x0005
  | 21 => 0x0307
  | 22 => 0x0101
  | 23 => 0x0403
  | 24 => 0x1a1a
  | 25 => 0x1b1b
  | 26 => 0x2121
  | 27 => 0x1c1c
  | 28 => 0x1919
  | 29 => 0x1818
  | 30 => 0x2020
  | 31 => 0x1d1d
  | 32 => 0x1e1e
  | 33 => 0x1f1f
  | 34 => 0x2323
  | 35 => 0x2222
  | 36 => 0x2626
  | 37 => 0x2424
  | 38 => 0x2526
  | 39 => 0x2529
  | 40 => 0x2924
  | 41 => 0x2525
  | 42 => 0x2926
  | 43 => 0x2924
  | 44 => 0x2425
  | 45 => 0x2b2b
  | 46 => 0x2828
  | 47 => 0x2a2a
  | 48 => 0x2727
  | 49 => 0x2828
  | 50 => 0x2727
  | 51 => 0x2629
  | 52 => 0x2429
  | 53 => 0x2625
  | 54 => 0x2b2b
  | 55 => 0x2a2a
  | 56 => 0x2a2a
  | 57 => 0x2b2b
  | 58 => 0x2828
  | 59 => 0x2727
  | _ => 0
def batch : Batch := ⟨2, cells, 0x0000, [0x060f,
0x0501,
0x040b,
0x0b05,
0x0104,
0x0d0a,
0x0f0f,
0x030c,
0x0803,
0x040a,
0x030b,
0x0809,
0x0c07,
0x020c,
0x0f09,
0x0e07,
0x0c03,
0x0808,
0xffff,
0xffff,
0xffff,
0xffff,
0xffff]⟩
theorem valid : good batch = true := by decide +kernel
theorem covered (i : Fin 2) : within (lane cells i.val) 23 := by
  have h := valid
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound batch h.2 i) (by decide)
#print axioms covered
end Fto.Join186Panel
