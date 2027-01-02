import Fto.Model
namespace Fto.Construct23.Index307.Part7
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s3603 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000701040200040103000602040605070207050301
def w3603 : List Move := [7,3,4,6,2,7,6,13,3,4,10,4,2,3,0,14,15,14,3,13,6,15,6]
theorem receipt3603 : within s3603 23 := by
  refine ⟨w3603, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3603 w3603 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s3641 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020600030501030004010402070605070207050301
def w3641 : List Move := [10,9,0,5,11,0,13,1,8,4,11,2,14,13,10,13,9,10,14,2,13,8,11]
theorem receipt3641 : within s3641 23 := by
  refine ⟨w3641, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3641 w3641 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s3643 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000300040100060204010402070605070207050301
def w3643 : List Move := [14,12,14,1,11,14,4,3,14,7,8,1,4,9,12,3,5,3,15,8,14,11,6]
theorem receipt3643 : within s3643 23 := by
  refine ⟨w3643, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3643 w3643 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s3707 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000701040202060507020400060600030507050301
def w3707 : List Move := [2,5,8,13,1,10,11,12,14,5,7,3,0,9,8,1,8,14,13,0,1,13,10]
theorem receipt3707 : within s3707 23 := by
  refine ⟨w3707, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3707 w3707 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s3711 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020701040201030004050702060600030507050301
def w3711 : List Move := [8,1,11,12,9,0,9,8,14,5,9,7,3,8,9,14,5,1,5,0,13,10,1]
theorem receipt3711 : within s3711 23 := by
  refine ⟨w3711, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3711 w3711 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s3729 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000300040105070206010402070600030507050301
def w3729 : List Move := [6,7,4,0,7,3,4,9,7,6,8,6,0,7,2,12,11,12,7,9,4,11,4]
theorem receipt3729 : within s3729 23 := by
  refine ⟨w3729, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3729 w3729 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt3603
end Fto.Construct23.Index307.Part7
