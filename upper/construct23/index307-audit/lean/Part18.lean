import Fto.Model
namespace Fto.Construct23.Index307.Part18
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s10386 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010402070100060204010705030600030507020605
def w10386 : List Move := [0,10,8,2,8,1,11,12,14,5,7,3,0,13,9,5,0,14,0,10,9,5]
theorem receipt10386 : within s10386 23 := by
  refine ⟨w10386, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10386 w10386 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s10400 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020402070105030107010300040600030507020605
def w10400 : List Move := [9,5,0,14,13,15,10,9,2,13,7,13,9,0,11,9,15,5,8,5,1,8,11]
theorem receipt10400 : within s10400 23 := by
  refine ⟨w10400, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10400 w10400 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s10451 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020300040101040207050301070600030507020605
def w10451 : List Move := [1,10,8,13,7,5,3,5,1,10,7,13,15,10,9,8,10,12,0,2,0,3,0]
theorem receipt10451 : within s10451 23 := by
  refine ⟨w10451, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10451 w10451 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s10534 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000401030001040207020400060301070507020605
def w10534 : List Move := [1,14,4,3,12,7,14,3,8,5,15,4,13,12,11,1,15,14,4,13,7,11]
theorem receipt10534 : within s10534 23 := by
  refine ⟨w10534, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10534 w10534 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s10768 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020402070102040006010300040305060003010705
def w10768 : List Move := [1,0,9,5,8,1,13,8,11,12,14,5,7,3,9,8,14,1,0,2,1,2,5]
theorem receipt10768 : within s10768 23 := by
  refine ⟨w10768, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10768 w10768 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s10850 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040207010605070200060204050600030300040103010705
def w10850 : List Move := [2,3,8,15,12,7,11,8,3,4,9,3,14,11,9,13,3,15,3,8,11,6,12]
theorem receipt10850 : within s10850 23 := by
  refine ⟨w10850, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s10850 w10850 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
#print axioms receipt10386
end Fto.Construct23.Index307.Part18
