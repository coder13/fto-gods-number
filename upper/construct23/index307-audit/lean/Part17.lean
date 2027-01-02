import Fto.Model
namespace Fto.Construct23.Index307.Part17
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s9719 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050301070501040207000401030602040007020605
def w9719 : List Move := [7,0,13,9,13,6,13,10,8,9,7,13,9,15,0,10,1,10,13,8,15,13,11]
theorem receipt9719 : within s9719 23 := by
  refine ⟨w9719, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9719 w9719 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s10018 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020305060005030107020701040300040107020605
def w10018 : List Move := [10,12,10,1,12,9,5,8,1,6,0,2,14,13,1,2,8,15,12,8,13,10,13]
theorem receipt10018 : within s10018 23 := by
  refine ⟨w10018, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10018 w10018 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s10039 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020301070500030506020400060300040107020605
def w10039 : List Move := [10,7,2,0,13,8,15,2,9,13,15,9,10,12,10,9,8,3,13,1,2,14,5]
theorem receipt10039 : within s10039 23 := by
  refine ⟨w10039, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10039 w10039 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s10166 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020305060000040103050301070402070107020605
def w10166 : List Move := [7,5,0,6,10,13,10,1,2,8,7,13,9,15,1,8,13,2,8,15,13,8,11]
theorem receipt10166 : within s10166 23 := by
  refine ⟨w10166, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10166 w10166 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s10307 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000600030501040207010705030400060207020605
def w10307 : List Move := [13,6,0,6,0,14,7,3,15,12,6,2,3,15,11,5,7,14,3,5,14,2,12]
theorem receipt10307 : within s10307 23 := by
  refine ⟨w10307, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10307 w10307 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s10376 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000402070105030107000401030600030507020605
def w10376 : List Move := [1,8,11,12,9,5,9,13,14,13,9,13,7,1,0,13,10,15,9,8,3,1,13]
theorem receipt10376 : within s10376 23 := by
  refine ⟨w10376, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10376 w10376 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt9719
end Fto.Construct23.Index307.Part17
