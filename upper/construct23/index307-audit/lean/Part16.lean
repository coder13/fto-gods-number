import Fto.Model
namespace Fto.Construct23.Index307.Part16
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s9259 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070503010300040105070206020701040400060206000305
def w9259 : List Move := [1,15,3,14,11,15,14,5,15,11,8,3,13,6,4,8,11,12,6,3,1,4]
theorem receipt9259 : within s9259 23 := by
  refine ⟨w9259, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9259 w9259 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s9309 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020300040105030107020605070400060206000305
def w9309 : List Move := [5,15,3,1,14,3,7,3,14,1,8,1,5,14,7,11,13,15,12,3,15,12,11]
theorem receipt9309 : within s9309 23 := by
  refine ⟨w9309, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9309 w9309 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s9499 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000301070500060204010402070702060506000305
def w9499 : List Move := [15,14,12,15,6,10,6,5,14,15,1,6,13,7,6,12,15,8,14,12,14,1,4]
theorem receipt9499 : within s9499 23 := by
  refine ⟨w9499, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9499 w9499 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s9655 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040207010301070500030506020400060401030007020605
def w9655 : List Move := [4,7,4,10,14,15,1,3,12,10,15,2,15,4,11,12,8,12,15,1,4,6]
theorem receipt9655 : within s9655 23 := by
  refine ⟨w9655, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9655 w9655 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s9688 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000705030100060204010402070401030007020605
def w9688 : List Move := [15,5,12,11,4,6,15,11,9,11,8,7,4,5,11,4,7,12,14,13,7,0,6]
theorem receipt9688 : within s9688 23 := by
  refine ⟨w9688, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9688 w9688 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s9715 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030107050701040200030506000401030602040007020605
def w9715 : List Move := [10,7,0,2,13,15,0,9,10,13,10,15,3,9,2,13,9,10,1,15,10,14,5]
theorem receipt9715 : within s9715 23 := by
  refine ⟨w9715, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s9715 w9715 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt9259
end Fto.Construct23.Index307.Part16
