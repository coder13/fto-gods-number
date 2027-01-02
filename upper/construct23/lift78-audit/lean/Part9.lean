import Fto.Model
namespace Fto.Construct23.Lift78.Part9
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s297 : State := readSite 0x2a2b28272b2a2924262b272828272a2425262529292625241d23201c22211b1a1f1e1918030506000602040002070104010300040605070203010705
def w297 : List Move := [2,7,11,6,7,4,14,0,12,11,8,12,2,15,12,15,4,7,13,14,4,14,4]
theorem receipt297 : within s297 23 := by
  refine ⟨w297, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s297 w297 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s298 : State := readSite 0x2a2b28272b2a2929252b2728272a282425262529262426241b23201c1d21221a1f1e1918070503010400060202060507010402070600030503000401
def w298 : List Move := [7,3,9,6,7,12,14,8,4,6,0,4,9,4,7,4,5,7,3,12,11,15,11]
theorem receipt298 : within s298 23 := by
  refine ⟨w298, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s298 w298 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s299 : State := readSite 0x2a2b28272b2a2929252b2728272a282425262529262426241b23201c1d21221a1f1e1918040207010605070205060003050301070401030004000602
def w299 : List Move := [3,6,15,14,4,1,7,5,14,12,15,13,14,15,1,12,15,6,8,4,11,12,11]
theorem receipt299 : within s299 23 := by
  refine ⟨w299, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s299 w299 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s301 : State := readSite 0x2a2b28272b2a2929252b2728272a282426262925242526241b23201c1d21221a1f1e1918040006020701040201070503000305060702060504010300
def w301 : List Move := [15,4,15,14,0,14,12,3,1,4,5,6,12,3,6,12,8,4,1,15,3,15,3]
theorem receipt301 : within s301 23 := by
  refine ⟨w301, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s301 w301 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s304 : State := readSite 0x2a2b28272b2a2929252b2728272a282426262925242526241b23201c1d21221a1f1e1918030004010402070105030107050702060600030504000602
def w304 : List Move := [2,7,11,15,11,4,15,0,11,15,12,8,12,7,2,15,13,11,7,3,6,15,12]
theorem receipt304 : within s304 23 := by
  refine ⟨w304, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s304 w304 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s327 : State := readSite 0x27282a282b2b26252928272a272a2b2629242526242429251b1d1f1e231a221c21201918030004010301070505060003020400060702060504020701
def w327 : List Move := [7,12,1,4,3,15,1,3,15,3,12,2,8,14,11,14,7,14,4,9,6,11,12]
theorem receipt327 : within s327 23 := by
  refine ⟨w327, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s327 w327 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt297
end Fto.Construct23.Lift78.Part9
