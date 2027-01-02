import Fto.Model
namespace Fto.Construct23.Lift78.Part10
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s332 : State := readSite 0x27282b282b2b26252627272a282a2a2929242426242529251b1d1f1e231a221c21201918030506000401030002060507010705030400060204020701
def w332 : List Move := [11,4,3,10,6,4,10,12,6,3,4,0,15,3,4,14,5,11,4,9,3,4,11]
theorem receipt332 : within s332 23 := by
  refine ⟨w332, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s332 w332 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s341 : State := readSite 0x2b282a272a2b2529292b27282a27282626252425242429261a1d231f1c1e211b22201918040006020701040205070206010705030305060004010300
def w341 : List Move := [6,0,3,15,3,6,11,6,7,12,0,5,7,2,15,14,0,15,6,4,11,15]
theorem receipt341 : within s341 23 := by
  refine ⟨w341, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s341 w341 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s349 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918060003050400060202070104020605070705030104010300
def w349 : List Move := [12,15,12,14,3,8,6,4,14,10,6,13,3,8,12,7,9,12,3,14,3,7,12]
theorem receipt349 : within s349 23 := by
  refine ⟨w349, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s349 w349 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s352 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070503010402070101030004020605070602040003050600
def w352 : List Move := [3,14,15,14,11,4,11,15,2,15,9,5,14,11,4,9,0,4,6,7,6,4,3]
theorem receipt352 : within s352 23 := by
  refine ⟨w352, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s352 w352 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s353 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918070503010401030002040006020605070402070103050600
def w353 : List Move := [1,6,12,11,14,12,6,0,12,7,12,1,6,13,15,14,7,12,9,6,11,15,12]
theorem receipt353 : within s353 23 := by
  refine ⟨w353, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s353 w353 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s354 : State := readSite 0x272b272b2a2a292929272828282b2a2626262525252424241b221f1a211d1e1c23201918060003050400060202070104000401030605070207050301
def w354 : List Move := [13,15,11,6,5,15,3,14,4,15,3,10,1,7,4,15,12,0,3,15,11,6,4]
theorem receipt354 : within s354 23 := by
  refine ⟨w354, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s354 w354 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt332
end Fto.Construct23.Lift78.Part10
