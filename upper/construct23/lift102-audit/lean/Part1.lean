import Fto.Model
namespace Fto.Construct23.Lift102.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s150 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020705030105060003010300040605070206020400
def w150 : List Move := [4,2,0,9,10,9,4,10,7,9,3,5,10,8,10,5,11,14,13,2,1,0,2]
theorem receipt150 : within s150 23 := by
  refine ⟨w150, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s150 w150 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s151 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020600030501030004010402070605070207050301
def w151 : List Move := [13,7,9,8,11,1,10,1,0,10,9,12,2,0,13,15,9,13,2,5,15,8,11]
theorem receipt151 : within s151 23 := by
  refine ⟨w151, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s151 w151 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s152 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040207010702060505060003000602040705030103000401
def w152 : List Move := [13,2,7,1,12,1,2,9,2,7,9,13,7,13,8,5,10,14,13,8,4,13,0]
theorem receipt152 : within s152 23 := by
  refine ⟨w152, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s152 w152 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s153 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020705030105060003010300040400060204020701
def w153 : List Move := [2,0,14,9,13,8,9,10,11,7,5,0,12,1,10,13,8,5,15,0,1,3,5]
theorem receipt153 : within s153 23 := by
  refine ⟨w153, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s153 w153 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s155 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050402070105030107000602040300040106050702
def w155 : List Move := [7,9,5,0,9,11,2,1,8,4,8,6,10,9,15,8,1,10,0,13,8,11]
theorem receipt155 : within s155 23 := by
  refine ⟨w155, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s155 w155 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s156 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000301070500060204010402070702060506000305
def w156 : List Move := [8,1,11,12,5,8,2,1,4,1,13,9,0,14,9,10,1,10,15,9,3,1,13]
theorem receipt156 : within s156 23 := by
  refine ⟨w156, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s156 w156 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt150
end Fto.Construct23.Lift102.Part1
