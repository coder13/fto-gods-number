import Fto.Model
namespace Fto.Construct23.Lift78.Part11
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s355 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070206050600030502070104020400060705030103000401
def w355 : List Move := [13,7,11,6,5,4,11,7,6,8,11,15,4,3,5,7,0,3,6,15,4]
theorem receipt355 : within s355 23 := by
  refine ⟨w355, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s355 w355 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s358 : State := readSite 0x2a272b2b282a26252627282b2a2827292625242929252424221b1e1f1d231a1c20211918040006020702060500040103000305060701040207050301
def w358 : List Move := [13,8,13,9,10,6,2,7,13,10,12,1,13,9,8,5,8,6,0,1,2,7,2]
theorem receipt358 : within s358 23 := by
  refine ⟨w358, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s358 w358 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s360 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918030506000702060501070503010402070401030006020400
def w360 : List Move := [1,10,13,10,0,11,1,0,4,1,2,6,0,10,1,13,7,9,2,7,13,0,2]
theorem receipt360 : within s360 23 := by
  refine ⟨w360, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s360 w360 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s361 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918030004010702060501040207020400060705030103050600
def w361 : List Move := [1,0,5,10,1,2,12,15,9,8,13,15,10,8,12,9,2,12,2,9,2,8,10]
theorem receipt361 : within s361 23 := by
  refine ⟨w361, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s361 w361 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s363 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918040103000600030501040207020400060702060507050301
def w363 : List Move := [13,0,13,9,12,15,1,5,1,5,15,0,13,10,12,2,9,12,8,2,9,5]
theorem receipt363 : within s363 23 := by
  refine ⟨w363, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s363 w363 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s381 : State := readSite 0x2a272b28272a24292527282b2a2b282625292924262425261920231f1e1c1d22211b1a18060003050401030002040006050702060705030104020701
def w381 : List Move := [8,12,6,13,6,12,15,3,4,6,11,9,11,15,6,4,0,4,1,14,11,12,11]
theorem receipt381 : within s381 23 := by
  refine ⟨w381, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s381 w381 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt355
end Fto.Construct23.Lift78.Part11
