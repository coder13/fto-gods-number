import Fto.Model
namespace Fto.Construct23.Index307.Part15
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s8831 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010301070501040207020605070602040006000305
def w8831 : List Move := [7,14,8,4,11,5,7,6,4,15,8,11,0,3,6,10,3,14,3,4,3,5,6]
theorem receipt8831 : within s8831 23 := by
  refine ⟨w8831, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8831 w8831 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s8839 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000701040205070206000401030705030106000305
def w8839 : List Move := [4,1,0,4,1,10,9,7,9,3,13,8,11,9,5,2,13,14,0,5,10,5,9]
theorem receipt8839 : within s8839 23 := by
  refine ⟨w8839, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8839 w8839 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s8860 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050401030000060204020701040705030106000305
def w8860 : List Move := [0,1,0,5,3,13,6,5,10,1,6,13,3,13,10,14,7,1,13,0,5,2,9]
theorem receipt8860 : within s8860 23 := by
  refine ⟨w8860, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8860 w8860 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s8899 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000701040200060204050702060705030106000305
def w8899 : List Move := [5,7,1,5,0,6,2,0,10,13,15,5,9,8,4,5,8,10,7,13,1,8,15]
theorem receipt8899 : within s8899 23 := by
  refine ⟨w8899, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8899 w8899 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s9078 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000705030105070206020400060402070106000305
def w9078 : List Move := [4,6,0,3,6,15,4,9,8,6,15,0,2,6,11,7,14,4,9,14,12,11,6]
theorem receipt9078 : within s9078 23 := by
  refine ⟨w9078, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9078 w9078 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s9163 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010301070505070206000602040701040206000305
def w9163 : List Move := [13,7,13,10,7,1,2,9,5,2,4,9,8,3,13,8,2,5,2,8,13,15,11]
theorem receipt9163 : within s9163 23 := by
  refine ⟨w9163, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9163 w9163 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt8831
end Fto.Construct23.Index307.Part15
