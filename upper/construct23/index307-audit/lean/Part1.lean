import Fto.Model
namespace Fto.Construct23.Index307.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s740 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050602040001040207050301070600030504010300
def w740 : List Move := [9,13,15,1,13,1,8,13,15,2,3,0,13,9,12,10,0,1,13,8,15,11,9]
theorem receipt740 : within s740 23 := by
  refine ⟨w740, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s740 w740 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s861 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020301070500030506010402070702060504010300
def w861 : List Move := [12,1,15,3,14,10,4,6,11,14,8,2,7,3,7,5,3,8,6,7,14,7,11]
theorem receipt861 : within s861 23 := by
  refine ⟨w861, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s861 w861 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s884 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050602040000030506020701040301070504010300
def w884 : List Move := [4,3,0,3,12,8,7,3,7,10,15,4,10,4,7,6,4,7,6,10,12,8,12]
theorem receipt884 : within s884 23 := by
  refine ⟨w884, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s884 w884 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s933 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020702060501040207000305060301070504010300
def w933 : List Move := [1,3,6,3,8,14,15,14,12,7,10,4,14,12,13,15,2,7,3,14,4,1,4]
theorem receipt933 : within s933 23 := by
  refine ⟨w933, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s933 w933 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s1065 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020301070501040207000401030305060006020400
def w1065 : List Move := [1,3,15,6,3,15,8,6,15,12,10,15,11,2,7,11,12,8,14,12,1,4,14]
theorem receipt1065 : within s1065 23 := by
  refine ⟨w1065, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1065 w1065 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s1276 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070503010305060005070206020701040300040106020400
def w1276 : List Move := [15,12,15,10,15,1,4,6,7,5,15,13,3,1,11,14,15,4,3,13,3,7,3]
theorem receipt1276 : within s1276 23 := by
  refine ⟨w1276, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1276 w1276 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt740
end Fto.Construct23.Index307.Part1
