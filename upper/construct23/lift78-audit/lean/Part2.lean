import Fto.Model
namespace Fto.Construct23.Lift78.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s59 : State := readSite 0x2a2b2a27272a262425282828272b2b242925292426262529231d21201f221e1c1b1a1918030004010702060501070503050600030402070106020400
def w59 : List Move := [4,7,5,3,7,13,11,15,12,6,11,5,7,12,3,14,13,11,14,5,7,12,11]
theorem receipt59 : within s59 23 := by
  refine ⟨w59, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s59 w59 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s60 : State := readSite 0x2a2b2a27272a262425282828272b2b242925292426262529231d21201f221e1c1b1a1918060507020600030501070503010402070400060203000401
def w60 : List Move := [4,7,14,7,6,9,11,15,11,2,14,8,4,14,7,4,15,5,15,12,9,15]
theorem receipt60 : within s60 23 := by
  refine ⟨w60, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s60 w60 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s64 : State := readSite 0x2a2b2a27272a292929282828272b2b262626252525242424221d20211f231e1c1b1a1918030004010301070502060507000602040701040203050600
def w64 : List Move := [1,13,15,10,9,8,5,9,0,12,6,0,5,9,0,5,15,2,12,9,2,0,10]
theorem receipt64 : within s64 23 := by
  refine ⟨w64, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s64 w64 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s65 : State := readSite 0x2a2b2a27272a292929282828272b2b262626252525242424221d20211f231e1c1b1a1918060003050300040101070503010402070602040007020605
def w65 : List Move := [13,12,11,7,14,3,1,15,6,3,8,12,14,13,3,7,6,15,1,11,12,11]
theorem receipt65 : within s65 23 := by
  refine ⟨w65, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s65 w65 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s66 : State := readSite 0x2a2b2727272a2929242b28282a2b28252626262525292424221d20211f231e1c1b1a1918070104020605070201030004000305060705030104000602
def w66 : List Move := [2,12,13,2,5,6,13,2,9,8,10,14,8,2,0,15,6,0,10,5,1,0,1]
theorem receipt66 : within s66 23 := by
  refine ⟨w66, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s66 w66 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s67 : State := readSite 0x2827272b272a2529242b2a282a2b28252426262925292624221d20211f231e1c1b1a1918060003050605070201070503020400060402070103000401
def w67 : List Move := [11,5,6,3,15,6,15,6,5,11,4,0,6,12,6,7,13,9,11,6,12,7,11]
theorem receipt67 : within s67 23 := by
  refine ⟨w67, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67 w67 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt59
end Fto.Construct23.Lift78.Part2
