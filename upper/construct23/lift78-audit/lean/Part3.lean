import Fto.Model
namespace Fto.Construct23.Lift78.Part3
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s74 : State := readSite 0x2b2b2b2a2a2a2925252828282727272626262425242929241c212223201f1e1d1b1a1918040103000402070102040006050600030702060507050301
def w74 : List Move := [10,7,8,5,1,2,0,9,4,0,9,11,1,5,2,6,5,10,14,0,2,0,10]
theorem receipt74 : within s74 23 := by
  refine ⟨w74, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74 w74 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s77 : State := readSite 0x2a2827272b2a2629242b27282a2b282529262526292425241c232021221f1e1d1b1a1918060507020300040102040006010705030305060007010402
def w77 : List Move := [13,9,13,2,7,0,9,0,6,0,7,5,1,11,1,13,10,0,2,4,10,0,5]
theorem receipt77 : within s77 23 := by
  refine ⟨w77, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s77 w77 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s78 : State := readSite 0x27272b2a2a2a2525292828282b272b2626262429242529241c222120231f1e1d1b1a1918040006020701040200030506000401030702060507050301
def w78 : List Move := [0,2,0,6,8,13,10,9,13,2,4,7,0,1,0,7,13,10,8,9,10,13,15]
theorem receipt78 : within s78 23 := by
  refine ⟨w78, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s78 w78 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s80 : State := readSite 0x27272b2a2a2a2525292828282b272b2626262429242529241c222120231f1e1d1b1a1918040103000602040002060507050600030701040203010705
def w80 : List Move := [9,0,2,0,1,6,1,5,14,0,9,11,9,10,13,0,1,15,5,7,1,8,9]
theorem receipt80 : within s80 23 := by
  refine ⟨w80, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s80 w80 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s123 : State := readSite 0x2b27272a2a2b2929262b2a2827282826262924252524252423201c22211e1d1b1f1a1918070206050301070500030506000602040402070103000401
def w123 : List Move := [12,7,4,15,9,3,9,6,11,12,6,5,15,11,14,5,11,8,14,4,3,7,3]
theorem receipt123 : within s123 23 := by
  refine ⟨w123, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s123 w123 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s125 : State := readSite 0x2b28272a2b2a2926292a2b2728272826292625242524242523201c22211e1d1b1f1a1918070104020605070200030506010705030401030006020400
def w125 : List Move := [14,4,0,14,7,14,10,3,6,4,14,13,11,4,7,3,14,13,1,6,15,11,15]
theorem receipt125 : within s125 23 := by
  refine ⟨w125, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s125 w125 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt74
end Fto.Construct23.Lift78.Part3
