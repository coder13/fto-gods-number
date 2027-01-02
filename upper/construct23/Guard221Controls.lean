import Guard221Symmetry

open Fto Fto.Construct23.Guard221Symmetry
open Fto.Construct23.GuardSideCodec Fto.Construct23.GuardPatternTransfer

-- Native side 0, partition 0, actions 37/302.
def control0Src : Slice := ⟨false, (fun i : Fin 12 => ([39,39,39,40,40,40,42,42,42,43,43,43] : List Nat).getD i.val 0)⟩
def control0Dst : Slice := ⟨false, (fun i : Fin 12 => ([39,39,39,40,40,43,40,42,42,42,43,43] : List Nat).getD i.val 0)⟩
def control0F (i : Fin 12) : Fin 12 := Fin.ofNat 12 (([11,9,10,1,2,4,0,6,7,8,5,3] : List Nat).getD i.val 0)
theorem control0 (s : State) (h : sliceMatch control0Src s) :
    sliceMatch control0Dst (Symmetry.act (8,6) (Symmetry.act (7,0) (run s [0,11]))) := by
  apply route_sound control0Src control0Dst [0,11] (7,0) (8,6) control0F
  · decide +kernel
  · decide +kernel
  · exact h

-- Native side 1, partition 0, actions 176/302.
def control1Src : Slice := ⟨true, (fun i : Fin 12 => ([36,36,36,37,37,37,38,38,38,41,41,41] : List Nat).getD i.val 0)⟩
def control1Dst : Slice := ⟨false, (fun i : Fin 12 => ([39,39,39,40,40,43,40,42,42,42,43,43] : List Nat).getD i.val 0)⟩
def control1F (i : Fin 12) : Fin 12 := Fin.ofNat 12 (([8,6,7,1,2,4,0,9,10,11,5,3] : List Nat).getD i.val 0)
theorem control1 (s : State) (h : sliceMatch control1Src s) :
    sliceMatch control1Dst (Symmetry.act (8,6) (Symmetry.act (7,4) (run s [3,8]))) := by
  apply route_sound control1Src control1Dst [3,8] (7,4) (8,6) control1F
  · decide +kernel
  · decide +kernel
  · exact h

