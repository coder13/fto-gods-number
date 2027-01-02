import Fto.Model
namespace Fto.Construct23.SharedStage4Trial.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s89648 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18060507020602040005030107010402070300040106000305
def w89648 : List Move := [9,14,11,15,14,8,11,1,15,12,10,12,15,12,14,2,7,13,15,4,13,3,13]
theorem receipt89648 : within s89648 23 := by
  refine ⟨w89648, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s89648 w89648 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
#print axioms receipt89648
end Fto.Construct23.SharedStage4Trial.Part1
