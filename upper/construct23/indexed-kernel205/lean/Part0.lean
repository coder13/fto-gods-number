import Fto.Model
namespace Fto.Construct23.Indexed205.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s154 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050705030100060204000401030702060507010402
def w154 : List Move := [12,10,5,11,14,11,4,1,11,14,13,11,12,14,12,10,6,4,15,12,0,14,4]
theorem receipt154 : within s154 23 := by
  refine ⟨w154, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s154 w154 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s195 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918030107050701040200060204020605070600030504010300
def w195 : List Move := [13,8,7,14,3,7,4,15,14,2,12,7,4,0,15,5,6,1,7,3,7,14,4]
theorem receipt195 : within s195 23 := by
  refine ⟨w195, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s195 w195 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s196 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918040103000605070202070104020400060301070503050600
def w196 : List Move := [13,8,4,15,4,14,3,14,15,12,2,0,5,4,7,12,15,1,11,12,11,15,12]
theorem receipt196 : within s196 23 := by
  refine ⟨w196, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s196 w196 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s197 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918070503010400060205060003010300040702060507010402
def w197 : List Move := [13,0,9,8,14,3,1,13,10,8,1,15,11,12,14,8,13,1,8,10,9,0,10]
theorem receipt197 : within s197 23 := by
  refine ⟨w197, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s197 w197 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s198 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918040207010305060001030004020400060301070506050702
def w198 : List Move := [9,13,11,7,8,9,2,13,2,14,15,12,1,2,9,11,13,1,10,1,13,0,5]
theorem receipt198 : within s198 23 := by
  refine ⟨w198, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s198 w198 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s199 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918040207010600030501030004020400060301070507020605
def w199 : List Move := [9,0,1,13,6,1,11,7,6,12,8,7,10,13,9,12,7,4,11,4,7,4,15]
theorem receipt199 : within s199 23 := by
  refine ⟨w199, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s199 w199 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt154
end Fto.Construct23.Indexed205.Part0
