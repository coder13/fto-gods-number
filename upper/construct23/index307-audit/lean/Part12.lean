import Fto.Model
namespace Fto.Construct23.Index307.Part12
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s6110 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040006020305060000040103050702060705030107010402
def w6110 : List Move := [13,2,9,10,7,5,3,5,8,15,13,9,2,0,4,11,13,1,10,13,8,11,0]
theorem receipt6110 : within s6110 23 := by
  refine ⟨w6110, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6110 w6110 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s6347 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010400060205030107050600030605070207010402
def w6347 : List Move := [2,3,8,11,12,11,15,3,15,8,12,14,12,15,3,1,13,11,15,8,6,12,11]
theorem receipt6347 : within s6347 23 := by
  refine ⟨w6347, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6347 w6347 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s6363 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050400060200040103010705030605070207010402
def w6363 : List Move := [6,13,15,2,4,14,11,14,13,14,3,7,11,12,15,11,1,13,14,12,0,12,14]
theorem receipt6363 : within s6363 23 := by
  refine ⟨w6363, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6363 w6363 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s6468 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050705030100040103000602040600030507010402
def w6468 : List Move := [5,12,14,7,9,7,4,7,13,12,6,11,9,12,5,15,12,7,1,11,7,13,15]
theorem receipt6468 : within s6468 23 := by
  refine ⟨w6468, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6468 w6468 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s6498 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000705030100060204050702060600030507010402
def w6498 : List Move := [6,9,10,9,2,4,2,0,4,5,15,13,9,5,0,4,13,2,9,11,4,2]
theorem receipt6498 : within s6498 23 := by
  refine ⟨w6498, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6498 w6498 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s6544 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050705030100060204000401030702060507010402
def w6544 : List Move := [12,10,5,11,14,11,4,1,11,14,13,11,12,14,12,10,6,4,15,12,0,14,4]
theorem receipt6544 : within s6544 23 := by
  refine ⟨w6544, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6544 w6544 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt6110
end Fto.Construct23.Index307.Part12
