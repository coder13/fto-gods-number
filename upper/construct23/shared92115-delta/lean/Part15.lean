import Fto.Model
namespace Fto.Construct23.SharedTrial.Part15
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s90992 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040207010401030000030506050301070400060207020605
def w90992 : List Move := [4,3,15,0,5,9,3,2,0,1,13,3,0,2,0,14,2,14,8,13,0,6,10]
theorem receipt90992 : within s90992 23 := by
  refine ⟨w90992, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s90992 w90992 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s91070 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040207010401030001070503020400060600030507020605
def w91070 : List Move := [6,12,5,2,8,6,8,1,10,0,3,8,3,8,5,1,2,1,11,0,3,7,9]
theorem receipt91070 : within s91070 23 := by
  refine ⟨w91070, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s91070 w91070 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s91136 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040207010602040000030506010300040301070507020605
def w91136 : List Move := [2,5,6,11,6,11,7,14,8,13,7,1,4,9,3,7,9,7,4,1,7,11,12]
theorem receipt91136 : within s91136 23 := by
  refine ⟨w91136, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s91136 w91136 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s91240 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040207010305060005070206020400060401030003010705
def w91240 : List Move := [13,2,11,14,8,4,1,15,3,7,6,13,3,9,12,10,6,11,12,2,4,3,6]
theorem receipt91240 : within s91240 23 := by
  refine ⟨w91240, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s91240 w91240 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s91660 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18060507020401030000060204000305060402070103010705
def w91660 : List Move := [6,7,13,8,4,10,9,0,2,5,3,13,14,10,11,13,10,0,4,14,5,9,0]
theorem receipt91660 : within s91660 23 := by
  refine ⟨w91660, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s91660 w91660 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt90992
end Fto.Construct23.SharedTrial.Part15
