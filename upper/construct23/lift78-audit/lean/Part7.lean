import Fto.Model
namespace Fto.Construct23.Lift78.Part7
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s247 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918040103000402070102040006020605070705030103050600
def w247 : List Move := [0,13,8,11,1,13,15,13,10,13,6,2,15,9,5,9,2,15,2,5,9,2,1]
theorem receipt247 : within s247 23 := by
  refine ⟨w247, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s247 w247 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s248 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918030004010400060202070104050702060600030507050301
def w248 : List Move := [5,9,8,1,6,10,4,1,0,13,12,10,13,1,10,6,8,2,15,9,0,10,5]
theorem receipt248 : within s248 23 := by
  refine ⟨w248, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s248 w248 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s249 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918040006020305060002060507010705030401030004020701
def w249 : List Move := [9,3,10,13,10,5,9,7,8,5,2,15,2,1,8,3,13,1,12,10,0,9,5]
theorem receipt249 : within s249 23 := by
  refine ⟨w249, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s249 w249 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s250 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918060204000600030502060507050301070401030007010402
def w250 : List Move := [3,15,11,7,12,9,3,7,12,8,7,2,12,9,7,12,6,4,7,9,6,4,15]
theorem receipt250 : within s250 23 := by
  refine ⟨w250, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s250 w250 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s251 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918070206050705030100030506020701040401030004000602
def w251 : List Move := [4,15,2,3,12,6,11,4,14,9,6,5,1,12,6,3,1,3,12,7,3,7,12]
theorem receipt251 : within s251 23 := by
  refine ⟨w251, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s251 w251 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s254 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918060507020300040105030107020701040600030504000602
def w254 : List Move := [4,14,4,9,7,11,6,4,11,8,6,8,15,3,4,6,13,15,12,1,4,11,7]
theorem receipt254 : within s254 23 := by
  refine ⟨w254, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s254 w254 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt247
end Fto.Construct23.Lift78.Part7
