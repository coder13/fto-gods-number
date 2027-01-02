import Fto.Model
namespace Fto.Construct23.Lift78.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s38 : State := readSite 0x2a2b2a272a2729292428282b27282b252626262525292424231d21201f221e1c1b1a1918030004010701040201070503000305060602040007020605
def w38 : List Move := [7,14,4,14,2,3,7,6,15,3,13,2,14,7,3,7,5,4,7,6,1,7,14]
theorem receipt38 : within s38 23 := by
  refine ⟨w38, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38 w38 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s39 : State := readSite 0x2a2b2a272a2729292428282b27282b252626262525292424231d21201f221e1c1b1a1918030506000401030002040006010402070702060503010705
def w39 : List Move := [3,12,11,8,3,6,8,12,15,11,14,10,11,8,14,3,7,3,14,0,4,15,12]
theorem receipt39 : within s39 23 := by
  refine ⟨w39, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s39 w39 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s47 : State := readSite 0x2827282b2b2a2525252a2a282b2727242426292929262624231d21201f221e1c1b1a1918070206050701040205030107000305060300040104000602
def w47 : List Move := [3,15,4,11,4,6,10,9,6,15,6,0,6,15,14,12,3,2,9,12,11,7,11]
theorem receipt47 : within s47 23 := by
  refine ⟨w47, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s47 w47 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s56 : State := readSite 0x272b2b2a2b2a29292928282827272a262524242625252426231d21201f221e1c1b1a1918030107050701040201030004000305060605070206020400
def w56 : List Move := [3,7,3,5,11,14,15,5,12,6,15,8,12,7,3,9,4,3,6,3,7,13,12]
theorem receipt56 : within s56 23 := by
  refine ⟨w56, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s56 w56 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s57 : State := readSite 0x272b2b2a2b2a29292928282827272a262524242625252426231d21201f221e1c1b1a1918060507020401030001040207000305060301070506020400
def w57 : List Move := [4,0,5,8,10,0,4,0,2,1,13,4,2,0,5,1,4,13,2,9,10,0,12]
theorem receipt57 : within s57 23 := by
  refine ⟨w57, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s57 w57 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s58 : State := readSite 0x272b2b2a2b2a29292928282827272a262524242625252426231d21201f221e1c1b1a1918060507020401030002040006050301070600030504020701
def w58 : List Move := [11,7,5,4,7,3,10,15,6,11,12,8,3,7,5,6,3,15,6,12,6,13,12]
theorem receipt58 : within s58 23 := by
  refine ⟨w58, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s58 w58 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt38
end Fto.Construct23.Lift78.Part1
