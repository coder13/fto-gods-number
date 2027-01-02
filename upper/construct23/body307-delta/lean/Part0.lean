import Fto.Model
namespace Fto.Construct23.BankDelta307.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s1083 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020301070502070104010300040305060006020400
def w1083 : List Move := [3,5,4,11,15,14,3,10,15,4,0,5,14,3,10,3,13,12,15,11,5,14,4]
theorem receipt1083 : within s1083 23 := by
  refine ⟨w1083, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1083 w1083 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s1086 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020605070205030107010300040305060006020400
def w1086 : List Move := [3,1,2,14,10,6,12,6,11,12,7,5,15,3,10,6,3,0,7,13,14,4,7]
theorem receipt1086 : within s1086 23 := by
  refine ⟨w1086, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1086 w1086 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s1255 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050701040205030107050600030300040106020400
def w1255 : List Move := [1,7,1,2,9,4,15,8,1,10,5,11,0,2,9,5,7,5,10,5,15,11,1]
theorem receipt1255 : within s1255 23 := by
  refine ⟨w1255, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1255 w1255 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s1361 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050301070505070206000401030402070106020400
def w1361 : List Move := [3,8,14,3,4,11,14,0,11,13,15,1,12,7,0,4,3,15,13,15,12,8,12]
theorem receipt1361 : within s1361 23 := by
  refine ⟨w1361, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1361 w1361 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s1439 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050300040105030107020605070402070106020400
def w1439 : List Move := [1,11,0,2,9,8,9,6,8,13,11,4,13,14,13,7,1,5,1,8,9,2,4]
theorem receipt1439 : within s1439 23 := by
  refine ⟨w1439, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1439 w1439 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s1556 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000402070105030107000401030605070206020400
def w1556 : List Move := [3,1,2,12,0,3,15,14,4,7,10,14,4,10,6,0,7,13,15,6,4,15,6]
theorem receipt1556 : within s1556 23 := by
  refine ⟨w1556, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1556 w1556 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt1083
end Fto.Construct23.BankDelta307.Part0
