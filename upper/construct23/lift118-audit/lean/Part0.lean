import Fto.Model
namespace Fto.Construct23.Lift118.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s87 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918040006020705030102070104050702060305060004010300
def w87 : List Move := [7,12,8,12,15,3,12,6,8,6,2,4,6,4,13,7,12,2,11,12,1,11,7]
theorem receipt87 : within s87 23 := by
  refine ⟨w87, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s87 w87 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s91 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918070503010400060205060003010402070401030007020605
def w91 : List Move := [12,6,7,14,8,4,9,11,6,4,5,3,14,2,7,14,13,11,4,14,2,4,14]
theorem receipt91 : within s91 23 := by
  refine ⟨w91, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s91 w91 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s92 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918070104020301070502040006010300040305060007020605
def w92 : List Move := [8,11,2,13,9,5,9,0,12,9,6,5,3,0,10,8,1,13,8,12,2,7,8]
theorem receipt92 : within s92 23 := by
  refine ⟨w92, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s92 w92 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s93 : State := readSite 0x2a2728272b282929252b272a282b2a2429242526242625261d22211c23201f1e1b1a1918060204000401030002070104050301070305060007020605
def w93 : List Move := [3,7,12,7,6,4,8,4,9,4,10,4,0,4,1,4,2,15,14,3,12,7,12]
theorem receipt93 : within s93 23 := by
  refine ⟨w93, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s93 w93 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s95 : State := readSite 0x27282a2b2827242629272a2b2b2a282925252624262524291d22211c23201f1e1b1a1918030107050305060005070206000602040701040204010300
def w95 : List Move := [4,3,14,12,10,7,14,15,8,14,13,14,2,14,0,15,14,7,5,14,3,6,15]
theorem receipt95 : within s95 23 := by
  refine ⟨w95, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s95 w95 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s100 : State := readSite 0x27282a2b2827242629272a2b2b2a282925252624262524291d22211c23201f1e1b1a1918060507020301070501030004010402070602040006000305
def w100 : List Move := [7,4,7,4,11,6,10,15,13,15,9,15,2,15,5,15,1,4,15,11,6,3,6]
theorem receipt100 : within s100 23 := by
  refine ⟨w100, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s100 w100 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt87
end Fto.Construct23.Lift118.Part0
