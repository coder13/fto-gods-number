import Fto.Model
namespace Fto.Construct23.Index307.Part10
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s4187 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020600030505030107050702060402070103000401
def w4187 : List Move := [7,2,0,13,10,13,6,0,13,9,7,13,9,2,7,1,2,9,5,15,5,8,12]
theorem receipt4187 : within s4187 23 := by
  refine ⟨w4187, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4187 w4187 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s4203 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020600030500060204050301070402070103000401
def w4203 : List Move := [12,3,4,1,4,2,15,0,3,0,14,7,12,11,6,7,5,3,14,13,7,14,12]
theorem receipt4203 : within s4203 23 := by
  refine ⟨w4203, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4203 w4203 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s4223 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000600030505030107020605070402070103000401
def w4223 : List Move := [4,7,11,5,6,4,7,3,1,11,8,14,12,9,12,5,6,11,9,3,6,15,14]
theorem receipt4223 : within s4223 23 := by
  refine ⟨w4223, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4223 w4223 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s4273 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070503010400060205060003050702060701040203000401
def w4273 : List Move := [8,5,7,9,2,0,5,6,8,10,5,14,12,9,3,5,1,5,2,12,0,9,13]
theorem receipt4273 : within s4273 23 := by
  refine ⟨w4273, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4273 w4273 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s4431 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000600030502070104010705030605070203000401
def w4431 : List Move := [7,6,3,1,4,2,6,7,13,15,6,9,7,4,11,1,4,14,0,12,3,7,4]
theorem receipt4431 : within s4431 23 := by
  refine ⟨w4431, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4431 w4431 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s4779 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000702060500060204010402070301070503000401
def w4779 : List Move := [6,13,6,12,7,12,1,11,15,6,10,12,3,7,11,5,9,7,11,2,4,11,6]
theorem receipt4779 : within s4779 23 := by
  refine ⟨w4779, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s4779 w4779 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt4187
end Fto.Construct23.Index307.Part10
