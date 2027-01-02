import Fto.Model
namespace Fto.Construct23.Index307.Part6
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s3379 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000600030505070206000401030701040207050301
def w3379 : List Move := [14,12,1,3,15,10,3,4,3,8,2,4,15,3,5,14,3,15,6,12,8,11]
theorem receipt3379 : within s3379 23 := by
  refine ⟨w3379, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3379 w3379 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s3399 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050600030500040103000602040701040207050301
def w3399 : List Move := [1,12,10,1,10,12,5,9,0,9,0,6,5,7,8,13,2,7,2,5,4,0]
theorem receipt3399 : within s3399 23 := by
  refine ⟨w3399, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3399 w3399 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s3414 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000401030005070206020400060701040207050301
def w3414 : List Move := [3,1,12,15,5,3,4,14,4,6,10,7,3,15,4,15,13,3,1,3,4,9,11]
theorem receipt3414 : within s3414 23 := by
  refine ⟨w3414, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3414 w3414 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s3419 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000300040102060507020400060701040207050301
def w3419 : List Move := [9,5,8,9,13,11,12,2,9,10,14,5,1,7,10,3,8,2,1,14,0,10,5]
theorem receipt3419 : within s3419 23 := by
  refine ⟨w3419, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3419 w3419 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s3476 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020305060001040207000401030400060207050301
def w3476 : List Move := [10,1,10,0,14,13,10,8,11,0,7,12,5,1,10,15,10,1,0,2,8,3,5]
theorem receipt3476 : within s3476 23 := by
  refine ⟨w3476, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3476 w3476 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s3596 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050401030002040006020701040605070207050301
def w3596 : List Move := [8,9,13,15,9,13,10,13,2,15,11,13,8,10,13,2,6,15,10,8,2,11,9]
theorem receipt3596 : within s3596 23 := by
  refine ⟨w3596, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3596 w3596 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt3379
end Fto.Construct23.Index307.Part6
