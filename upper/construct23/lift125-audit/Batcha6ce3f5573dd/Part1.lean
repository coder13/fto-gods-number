import Fto.Model
namespace Fto.Construct23.Batcha6ce3f5573dd.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s413 : State := readSite 0x2a2a2a2b27272625292827282b2b282429252526242629241923201f1e1c1d21221b1a18060204000701040201030004020605070600030507050301
def w413 : List Move := [9,5,1,2,12,5,15,13,2,3,9,0,14,15,5,0,12,10,1,10,13,1,0]
theorem receipt413 : within s413 23 := by
  refine ⟨w413, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s413 w413 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt413
end Fto.Construct23.Batcha6ce3f5573dd.Part1
