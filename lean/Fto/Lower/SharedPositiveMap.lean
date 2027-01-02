import Fto.Lower.SharedPositive

/-! One 18-turn word from the CPU search covers 48 distinct entries of
the checked 11,520-row corner table. Only lane zero is used here. -/
namespace Fto.Lower.SharedPositive.Example
open Fibre Sliced

private def reps : Rows := byte 0x070104020702060501070503050600030602040004010300
private def word : List Move := [12,14,10,1,12,6,12,14,12,9,2,4,6,11,15,11,7,11]

private theorem hit : within (lane (starts reps) 0) 18 :=
  ⟨word,by decide,0,funext (by decide +kernel : ∀ i,
    run (lane (starts reps) 0) word i = Orbit.frame 0 i)⟩

def targetIndex (a : Image) : Fin 11520 :=
  Fin.ofNat 11520 (index 0x132a0ee20d282b3822df14330ffe0c41227b14ac25ff18901e690de605e3283806ff24252c622b142a1b045b2cdc0517066803d517eb2a79085400ec1f5b26f10cc12c0a07fb09ea0f3f16e520da01fa057d111c06530b450e410c7b29510001 a.val)

theorem distinct : ∀ a b, targetIndex a = targetIndex b → a = b := by decide +kernel

set_option maxHeartbeats 10000000 in
private theorem check : ∀ a : Image,
    Check reps (a.val <<< (16 * (targetIndex a).val)) (targetIndex a) := by
  unfold Check
  decide +kernel

theorem fortyEight (a : Image) :
    within (join solved (corner (targetIndex a))) 18 := by
  apply lift_lane (check a)
  have e : ∀ b : Image, (rep (b.val <<< (16 * (targetIndex b).val)) (targetIndex b).val).val = 0 :=
    by decide +kernel
  rw [e]
  exact hit

#print axioms fortyEight
end Fto.Lower.SharedPositive.Example
