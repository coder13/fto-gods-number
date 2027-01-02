import Fto.Model
namespace Fto.Construct23.Index307.Part19
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s11323 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050300040100060204010402070605070203010705
def w11323 : List Move := [3,2,7,9,8,5,12,0,1,0,11,13,8,5,12,6,2,0,7,1,13,2]
theorem receipt11323 : within s11323 23 := by
  refine ⟨w11323, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s11323 w11323 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
#print axioms receipt11323
end Fto.Construct23.Index307.Part19
