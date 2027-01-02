import Fto.Model
namespace Fto.Construct23.Index307.Part8
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s3730 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000401030002060507010402070600030507050301
def w3730 : List Move := [15,5,14,3,7,14,7,9,7,11,8,5,3,14,3,14,4,7,6,13,7,0,6]
theorem receipt3730 : within s3730 23 := by
  refine ⟨w3730, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3730 w3730 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s3789 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050300040102040006020701040702060507050301
def w3789 : List Move := [10,8,9,8,5,11,9,13,9,4,11,2,14,10,5,10,14,8,2,9,13,11]
theorem receipt3789 : within s3789 23 := by
  refine ⟨w3789, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3789 w3789 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s3797 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000701040201030004000602040702060507050301
def w3797 : List Move := [1,14,3,14,3,8,4,11,7,5,6,7,12,14,7,13,14,1,4,15,13,7,11]
theorem receipt3797 : within s3797 23 := by
  refine ⟨w3797, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3797 w3797 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s3800 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040207010401030000030506000602040702060507050301
def w3800 : List Move := [12,10,11,14,4,11,6,1,11,12,5,6,13,14,15,1,7,12,3,4,3,10,15]
theorem receipt3800 : within s3800 23 := by
  refine ⟨w3800, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3800 w3800 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s3804 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040207010401030005060003020400060702060507050301
def w3804 : List Move := [9,8,9,11,12,10,9,10,1,10,14,5,7,3,5,8,1,13,14,2,0,2,5]
theorem receipt3804 : within s3804 23 := by
  refine ⟨w3804, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3804 w3804 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s3820 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020401030002070104000305060702060507050301
def w3820 : List Move := [15,6,7,1,7,11,8,4,3,4,5,15,13,14,4,3,1,12,15,12,13,7,11]
theorem receipt3820 : within s3820 23 := by
  refine ⟨w3820, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3820 w3820 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt3730
end Fto.Construct23.Index307.Part8
