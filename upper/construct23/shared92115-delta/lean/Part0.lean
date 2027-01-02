import Fto.Model
namespace Fto.Construct23.SharedTrial.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s19349 : State := readSite 0x28272b2a2728292925282b2a2b272a2629262424252426251d202322211f1e1c1a1b1918060003050300040101070503020701040602040006050702
def w19349 : List Move := [9,2,3,14,15,11,6,13,11,0,3,12,9,8,4,2,15,11,12,14,4,1,3]
theorem receipt19349 : within s19349 23 := by
  refine ⟨w19349, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s19349 w19349 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s22220 : State := readSite 0x28272b2a2728292925282b2a2b272a2629262424252426251d202322211f1e1c1a1b1918070206050401030000030506020701040602040003010705
def w22220 : List Move := [10,0,14,7,12,0,6,7,6,13,11,5,7,3,9,2,14,7,4,3,15,0,6]
theorem receipt22220 : within s22220 23 := by
  refine ⟨w22220, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s22220 w22220 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s37188 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070503010602040000040103020701040605070203050600
def w37188 : List Move := [1,2,14,7,14,0,12,8,7,12,15,5,7,12,6,7,5,8,7,2,6,3,4]
theorem receipt37188 : within s37188 23 := by
  refine ⟨w37188, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s37188 w37188 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s38441 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030107050600030502070104050702060602040003000401
def w38441 : List Move := [4,6,5,11,13,1,0,9,0,9,11,7,3,14,5,1,0,9,10,8,15,5,1]
theorem receipt38441 : within s38441 23 := by
  refine ⟨w38441, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38441 w38441 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s38529 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030107050702060501040207000602040305060003000401
def w38529 : List Move := [0,5,0,15,3,9,15,11,7,12,7,9,6,3,8,12,14,3,12,7,9,13,6]
theorem receipt38529 : within s38529 23 := by
  refine ⟨w38529, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38529 w38529 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s38698 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918040006020705030102060507050600030402070103000401
def w38698 : List Move := [1,8,5,4,3,6,2,7,11,7,6,11,13,12,15,8,14,11,12,9,12,15,8]
theorem receipt38698 : within s38698 23 := by
  refine ⟨w38698, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38698 w38698 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt19349
end Fto.Construct23.SharedTrial.Part0
