import Fto.Model
namespace Fto.Construct23.Lift102.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s3 : State := readSite 0x2b2a2a28272a262929282728272b2b262926252425242524211d23221f201e1c1b1a1918060507020300040101070503020400060402070106000305
def w3 : List Move := [8,4,13,0,5,9,5,0,14,9,5,2,6,8,3,14,8,13,1,2,13,8,5]
theorem receipt3 : within s3 23 := by
  refine ⟨w3, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s3 w3 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s28 : State := readSite 0x2827282b272a2625242a2a282b2b27252924262429292526201d22231f211e1c1b1a1918030506000602040001030004020701040301070506050702
def w28 : List Move := [15,9,4,3,4,6,15,6,3,8,14,15,2,9,15,3,1,15,12,3,6,4,3]
theorem receipt28 : within s28 23 := by
  refine ⟨w28, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s28 w28 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s36 : State := readSite 0x28272a2b272a292925282a28272b2b242626292525262424231d21201f221e1c1b1a1918030506000705030102040006010402070300040107020605
def w36 : List Move := [14,15,12,6,7,13,15,4,6,3,9,11,5,4,3,12,1,11,13,6,7,6]
theorem receipt36 : within s36 23 := by
  refine ⟨w36, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s36 w36 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s76 : State := readSite 0x2a2827272b2a2629242b27282a2b282529262526292425241c202322211f1e1d1b1a1918070104020300040105030107050600030605070204000602
def w76 : List Move := [4,15,11,9,15,12,6,8,4,7,11,14,13,10,4,6,15,4,3,6,11,12,8]
theorem receipt76 : within s76 23 := by
  refine ⟨w76, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s76 w76 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s148 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050701040205030107000602040305060004010300
def w148 : List Move := [9,15,0,13,10,12,1,10,9,15,5,8,2,5,8,5,15,13,11,12,9,13,8]
theorem receipt148 : within s148 23 := by
  refine ⟨w148, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s148 w148 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s149 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050605070200040103010705030402070106020400
def w149 : List Move := [4,10,14,3,15,3,6,13,1,3,1,14,4,7,14,2,14,4,14,0,7,14,3]
theorem receipt149 : within s149 23 := by
  refine ⟨w149, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s149 w149 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
#print axioms receipt3
end Fto.Construct23.Lift102.Part0
