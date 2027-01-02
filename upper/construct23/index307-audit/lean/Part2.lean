import Fto.Model
namespace Fto.Construct23.Index307.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s1293 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020600030505030107050702060300040106020400
def w1293 : List Move := [12,15,3,6,15,11,5,7,12,13,2,12,8,10,6,2,9,5,9,10,1,12,8]
theorem receipt1293 : within s1293 23 := by
  refine ⟨w1293, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1293 w1293 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s1318 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050402070102060507050301070300040106020400
def w1318 : List Move := [8,1,2,8,10,0,11,12,14,5,7,3,0,5,1,13,1,0,14,5,0,10,9]
theorem receipt1318 : within s1318 23 := by
  refine ⟨w1318, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1318 w1318 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s1370 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050605070200040103010705030402070106020400
def w1370 : List Move := [4,10,14,3,15,3,6,13,1,3,14,1,4,7,14,2,14,4,14,7,0,14,3]
theorem receipt1370 : within s1370 23 := by
  refine ⟨w1370, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1370 w1370 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s1428 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000705030105060003020605070402070106020400
def w1428 : List Move := [4,3,6,12,14,1,4,2,0,3,0,3,7,4,3,5,7,14,3,15,13,7,14]
theorem receipt1428 : within s1428 23 := by
  refine ⟨w1428, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1428 w1428 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s1448 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000605070205030107050600030701040206020400
def w1448 : List Move := [9,13,15,5,9,15,8,11,8,5,6,15,13,0,13,0,13,11,2,8,10,9,0]
theorem receipt1448 : within s1448 23 := by
  refine ⟨w1448, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1448 w1448 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s1499 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050300040105030107050702060701040206020400
def w1499 : List Move := [0,6,15,4,7,1,0,4,3,2,15,10,4,15,12,7,8,11,12,5,14,3]
theorem receipt1499 : within s1499 23 := by
  refine ⟨w1499, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1499 w1499 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt1293
end Fto.Construct23.Index307.Part2
