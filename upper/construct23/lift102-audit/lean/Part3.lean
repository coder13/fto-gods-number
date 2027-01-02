import Fto.Model
namespace Fto.Construct23.Lift102.Part3
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s235 : State := readSite 0x282a2b2a272b2625292b272728282a242629252429262425211f1c22231d201e1a1b1918030506000301070505070206010300040701040204000602
def w235 : List Move := [5,7,8,13,9,0,13,6,8,2,13,10,14,13,7,9,12,2,13,2,5,10,13]
theorem receipt235 : within s235 23 := by
  refine ⟨w235, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s235 w235 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s253 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918030506000701040205070206050301070300040104000602
def w253 : List Move := [15,11,12,3,6,7,9,15,14,12,3,8,2,12,9,15,9,4,6,11,15,3,6]
theorem receipt253 : within s253 23 := by
  refine ⟨w253, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s253 w253 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s275 : State := readSite 0x282b272a2b2b2629262a2827272a28262929242425242525221f1c21201d231e1a1b1918040006020300040101040207050600030605070207050301
def w275 : List Move := [11,6,13,15,11,15,3,14,2,3,15,3,5,12,15,14,4,8,6,2,12,3,7]
theorem receipt275 : within s275 23 := by
  refine ⟨w275, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s275 w275 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s351 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070503010701040201030004050702060602040003050600
def w351 : List Move := [1,3,12,3,6,12,0,11,7,6,4,3,1,13,12,14,9,12,15,11,4,6,12]
theorem receipt351 : within s351 23 := by
  refine ⟨w351, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s351 w351 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s365 : State := readSite 0x2a272b2b282a26252427282b272a282926252629252924241d1b1e1f1a23221c20211918030004010602040002060507050301070305060007010402
def w365 : List Move := [1,8,2,5,2,0,5,3,13,8,4,8,3,0,10,8,1,8,12,2,12,2,0]
theorem receipt365 : within s365 23 := by
  refine ⟨w365, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s365 w365 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s378 : State := readSite 0x2b2a2728272a26292427282b2a2b282524292926252425261920231c1e221d1f211b1a18060204000402070102060507010705030600030504010300
def w378 : List Move := [8,1,15,5,8,12,9,5,1,13,1,0,12,9,13,10,15,5,1,6,2,1,13]
theorem receipt378 : within s378 23 := by
  refine ⟨w378, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s378 w378 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt235
end Fto.Construct23.Lift102.Part3
