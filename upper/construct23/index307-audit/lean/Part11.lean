import Fto.Model
namespace Fto.Construct23.Index307.Part11
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s4905 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020300040105030107050600030602040004020701
def w4905 : List Move := [4,14,12,7,12,15,1,15,10,4,8,2,15,3,5,12,3,14,4,6,15,8,11]
theorem receipt4905 : within s4905 23 := by
  refine ⟨w4905, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4905 w4905 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s4979 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050300040102060507050301070602040004020701
def w4979 : List Move := [4,15,11,15,5,15,10,4,8,11,7,0,6,10,6,4,6,3,5,15,6,7]
theorem receipt4979 : within s4979 23 := by
  refine ⟨w4979, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4979 w4979 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s5003 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000301070502060507000401030305060004020701
def w5003 : List Move := [15,2,0,2,5,7,1,5,11,12,2,1,2,15,13,10,9,11,13,10,12,9,2]
theorem receipt5003 : within s5003 23 := by
  refine ⟨w5003, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s5003 w5003 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s5316 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020705030105060003010300040400060204020701
def w5316 : List Move := [8,9,15,10,5,8,12,5,10,0,15,2,15,13,11,12,1,10,1,0,13,0,2]
theorem receipt5316 : within s5316 23 := by
  refine ⟨w5316, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s5316 w5316 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s5506 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020705030102060507010300040600030504020701
def w5506 : List Move := [3,12,0,7,6,15,13,7,4,11,0,15,4,10,7,3,0,14,3,6,9,7,3]
theorem receipt5506 : within s5506 23 := by
  refine ⟨w5506, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s5506 w5506 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s5723 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000600030502060507020400060301070504020701
def w5723 : List Move := [12,0,6,13,6,9,8,5,8,5,0,6,8,10,9,12,9,13,14,4,10,0,5]
theorem receipt5723 : within s5723 23 := by
  refine ⟨w5723, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s5723 w5723 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
#print axioms receipt4905
end Fto.Construct23.Index307.Part11
