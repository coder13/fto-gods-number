import Fto.Model
namespace Fto.Construct23.SharedTrial.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s40624 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070206050305060002040006000401030705030107010402
def w40624 : List Move := [1,13,4,11,6,11,10,4,3,14,12,5,10,14,11,10,5,12,11,1,11,4,6]
theorem receipt40624 : within s40624 23 := by
  refine ⟨w40624, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s40624 w40624 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s40896 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918040006020705030100040103050600030605070207010402
def w40896 : List Move := [3,12,10,5,15,5,10,13,14,5,0,12,0,14,7,1,0,5,0,2,14,8,9]
theorem receipt40896 : within s40896 23 := by
  refine ⟨w40896, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s40896 w40896 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s40984 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030506000602040001030004050301070605070207010402
def w40984 : List Move := [15,6,1,12,0,9,2,5,1,5,7,13,7,9,8,7,11,5,2,4,8,13,1]
theorem receipt40984 : within s40984 23 := by
  refine ⟨w40984, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s40984 w40984 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s41206 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918060003050602040002060507000401030301070507010402
def w41206 : List Move := [1,13,14,11,6,11,15,12,9,11,15,10,8,12,11,10,8,11,4,3,7,1,11]
theorem receipt41206 : within s41206 23 := by
  refine ⟨w41206, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s41206 w41206 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s41230 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030004010305060002060507000602040301070507010402
def w41230 : List Move := [11,4,1,12,13,0,13,0,5,11,9,14,9,2,15,12,13,9,11,1,10,9,8]
theorem receipt41230 : within s41230 23 := by
  refine ⟨w41230, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s41230 w41230 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s41893 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070104020301070505060003010300040605070204000602
def w41893 : List Move := [15,4,5,6,2,13,1,13,7,0,3,8,1,8,10,3,14,13,1,14,5,0]
theorem receipt41893 : within s41893 23 := by
  refine ⟨w41893, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s41893 w41893 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt40624
end Fto.Construct23.SharedTrial.Part2
