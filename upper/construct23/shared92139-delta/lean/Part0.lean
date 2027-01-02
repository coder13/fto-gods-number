import Fto.Model
namespace Fto.Construct23.SharedFinalTrial.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s21025 : State := readSite 0x28272b2a2728292925282b2a2b272a2629262424252426251d202322211f1e1c1a1b1918070206050400060202070104000401030301070506000305
def w21025 : List Move := [10,1,13,7,2,4,14,11,12,6,13,7,4,14,7,14,2,5,15,8,11,14,3]
theorem receipt21025 : within s21025 23 := by
  refine ⟨w21025, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s21025 w21025 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s38692 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070503010605070202040006050600030402070103000401
def w38692 : List Move := [9,13,15,11,4,3,10,7,3,7,12,0,7,10,6,11,0,6,7,11,4,1,8]
theorem receipt38692 : within s38692 23 := by
  refine ⟨w38692, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38692 w38692 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s38780 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070503010602040000030506020605070402070103000401
def w38780 : List Move := [4,15,1,12,5,9,2,3,10,9,11,7,2,5,10,1,15,2,9,12,10,8,5]
theorem receipt38780 : within s38780 23 := by
  refine ⟨w38780, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38780 w38780 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s38983 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070104020301070502040006050600030605070203000401
def w38983 : List Move := [11,6,9,10,14,8,13,6,0,1,2,13,2,12,5,7,2,8,4,5,14,13]
theorem receipt38983 : within s38983 23 := by
  refine ⟨w38983, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38983 w38983 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s40905 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030107050300040102040006050600030605070207010402
def w40905 : List Move := [4,6,13,8,9,0,11,13,1,11,2,9,10,4,1,5,10,9,15,5,11,0,6]
theorem receipt40905 : within s40905 23 := by
  refine ⟨w40905, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s40905 w40905 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s43222 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918040006020705030102060507020701040401030006000305
def w43222 : List Move := [7,14,8,5,11,10,0,14,1,5,4,2,13,1,12,15,13,10,0,6,10,13,10]
theorem receipt43222 : within s43222 23 := by
  refine ⟨w43222, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43222 w43222 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
#print axioms receipt21025
end Fto.Construct23.SharedFinalTrial.Part0
