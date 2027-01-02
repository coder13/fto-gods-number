import Fto.Model
namespace Fto.Construct23.Lift118.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s273 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918040006020701040200040103000305060705030107020605
def w273 : List Move := [9,13,2,9,4,10,15,9,13,8,4,13,0,1,13,7,10,14,9,13,15,9,2]
theorem receipt273 : within s273 23 := by
  refine ⟨w273, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s273 w273 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s409 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18070206050400060202070104010705030305060004010300
def w409 : List Move := [4,11,7,4,7,1,4,13,7,3,1,15,12,15,8,14,11,14,15,9,5,14,15]
theorem receipt409 : within s409 23 := by
  refine ⟨w409, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s409 w409 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s414 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18030506000701040205030107020605070602040003000401
def w414 : List Move := [2,8,6,8,10,13,8,4,9,8,11,13,8,10,1,13,4,1,15,14,2,13,1]
theorem receipt414 : within s414 23 := by
  refine ⟨w414, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s414 w414 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s415 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18030506000605070202040006010705030401030004020701
def w415 : List Move := [1,10,0,10,11,13,9,11,2,5,15,6,5,8,9,13,9,3,13,6,0,2,8]
theorem receipt415 : within s415 23 := by
  refine ⟨w415, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s415 w415 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt273
end Fto.Construct23.Lift118.Part2
