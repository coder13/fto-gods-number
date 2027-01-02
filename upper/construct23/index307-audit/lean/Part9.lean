import Fto.Model
namespace Fto.Construct23.Index307.Part9
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s3826 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000401030001040207000305060702060507050301
def w3826 : List Move := [7,12,10,11,15,3,1,3,7,6,5,12,15,13,7,11,15,6,8,12,1,4,6]
theorem receipt3826 : within s3826 23 := by
  refine ⟨w3826, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3826 w3826 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s3831 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020600030500040103010402070702060507050301
def w3831 : List Move := [14,4,14,13,14,7,1,15,11,10,7,5,12,3,14,3,14,4,0,3,9,3,7]
theorem receipt3831 : within s3831 23 := by
  refine ⟨w3831, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3831 w3831 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s3946 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000402070102060507010705030305060003000401
def w3946 : List Move := [12,1,7,11,15,3,7,3,1,15,10,4,14,11,4,10,12,1,3,6,4,13,11]
theorem receipt3946 : within s3946 23 := by
  refine ⟨w3946, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3946 w3946 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s3956 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000605070205030107020701040305060003000401
def w3956 : List Move := [15,14,4,8,9,11,6,12,10,15,12,1,11,15,3,6,2,3,7,14,4,0]
theorem receipt3956 : within s3956 23 := by
  refine ⟨w3956, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3956 w3956 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s4056 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020605070205060003000602040705030103000401
def w4056 : List Move := [0,9,3,7,11,6,15,14,10,12,11,1,4,7,11,4,0,13,14,11,1,12,15]
theorem receipt4056 : within s4056 23 := by
  refine ⟨w4056, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4056 w4056 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s4057 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040207010702060505060003000602040705030103000401
def w4057 : List Move := [12,10,12,5,3,14,3,14,11,12,1,11,13,4,6,15,4,1,11,7,6,10,15]
theorem receipt4057 : within s4057 23 := by
  refine ⟨w4057, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4057 w4057 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt3826
end Fto.Construct23.Index307.Part9
