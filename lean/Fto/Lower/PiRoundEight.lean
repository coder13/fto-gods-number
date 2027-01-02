import Fto.Model

/-! Labelled replays of three proposed 24-turn scrambles from Pi round 8. -/
namespace Fto.Lower.PiRoundEight
open Fto
set_option maxHeartbeats 2000000000

def decode (w : List Nat) : List Move := w.map (Fin.ofNat 16)
def labelled : State := fun i => i.val

def candidate0 := decode [1,13,7,6,11,14,13,1,3,7,6,10,15,6,5,11,15,5,2,10,13,10,13,5]
def witness0 := decode [1,13,7,6,11,14,13,1,3,7,6,10,15,6,5,11,15,10]
theorem replay0 : ∀ i : Site,
    run labelled candidate0 i = run labelled witness0 i := by
  decide +kernel
theorem length0 : (witness0).length ≤ 23 := by decide +kernel

def candidate1 := decode [1,13,7,6,11,14,13,1,3,7,6,10,15,6,5,11,15,5,9,10,10,10,13,11]
def witness1 := decode [1,13,7,6,11,14,13,1,3,7,6,10,15,6,5,11,15,5,9,13,11]
theorem replay1 : ∀ i : Site,
    run labelled candidate1 i = run labelled witness1 i := by
  decide +kernel
theorem length1 : (witness1).length ≤ 23 := by decide +kernel

def candidate2 := decode [1,13,7,6,11,14,13,1,3,7,6,10,15,6,5,11,15,5,9,10,3,10,13,8]
def witness2 := decode [1,13,7,6,11,14,13,1,3,7,6,10,15,6,5,11,15,5,9,2,3,13,8]
theorem replay2 : ∀ i : Site,
    run labelled candidate2 i = run labelled witness2 i := by
  decide +kernel
theorem length2 : (witness2).length ≤ 23 := by decide +kernel

end Fto.Lower.PiRoundEight
