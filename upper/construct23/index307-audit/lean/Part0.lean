import Fto.Model
namespace Fto.Construct23.Index307.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s127 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050701040205030107000602040305060004010300
def w127 : List Move := [5,9,5,15,13,9,13,15,10,8,11,2,5,8,6,8,15,11,10,9,2]
theorem receipt127 : within s127 23 := by
  refine ⟨w127, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s127 w127 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s139 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020701040205030107020400060305060004010300
def w139 : List Move := [10,4,13,8,13,2,1,5,7,9,3,8,13,1,12,9,8,13,10,15,1,0,3]
theorem receipt139 : within s139 23 := by
  refine ⟨w139, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s139 w139 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s328 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030107050305060005070206020400060402070104010300
def w328 : List Move := [8,13,1,5,11,12,13,9,5,9,14,10,5,9,2,7,3,1,8,14,0,10,5]
theorem receipt328 : within s328 23 := by
  refine ⟨w328, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s328 w328 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s332 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050605070205030107020400060402070104010300
def w332 : List Move := [1,5,1,5,15,9,5,15,10,8,11,10,5,10,8,6,15,2,8,11,9,10]
theorem receipt332 : within s332 23 := by
  refine ⟨w332, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s332 w332 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s441 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070503010400060200030506050702060701040204010300
def w441 : List Move := [8,13,9,15,9,8,5,15,2,0,3,0,13,9,12,1,10,13,15,11,5,9,13]
theorem receipt441 : within s441 23 := by
  refine ⟨w441, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s441 w441 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s631 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030107050701040200030506020400060605070204010300
def w631 : List Move := [5,1,10,13,12,9,5,10,1,5,6,12,5,11,2,0,10,6,9,8,11,8,2]
theorem receipt631 : within s631 23 := by
  refine ⟨w631, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s631 w631 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
#print axioms receipt127
end Fto.Construct23.Index307.Part0
