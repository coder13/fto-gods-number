import Fto.Model
namespace Fto.Construct23.Lift78.Part6
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s208 : State := readSite 0x2b2b2728282b2626292a2a27272a28262929242425242525221d1c2120231f1e1a1b1918040006020705030105060003050702060300040107010402
def w208 : List Move := [11,15,10,12,11,15,0,11,15,4,8,12,6,4,6,4,8,15,5,6,15,3,7]
theorem receipt208 : within s208 23 := by
  refine ⟨w208, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s208 w208 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s214 : State := readSite 0x272b272a2b28242529282a2a2b2728262524262925242926221d1c2120231f1e1a1b1918070104020702060505060003050301070300040106020400
def w214 : List Move := [2,8,14,9,13,9,2,0,9,11,15,10,8,14,13,0,1,4,5,1,8,10,0]
theorem receipt214 : within s214 23 := by
  refine ⟨w214, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s214 w214 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s224 : State := readSite 0x2a2a28272a272924252b282b282b27242625252629262429221d1c2120231f1e1a1b1918070503010400060201030004010402070702060503050600
def w224 : List Move := [13,15,0,1,0,9,2,5,12,9,8,4,8,10,5,15,1,10,6,0,13,2,9]
theorem receipt224 : within s224 23 := by
  refine ⟨w224, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s224 w224 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s233 : State := readSite 0x282a2b2a272b2625292b272728282a242629252429262425211f1c22231d201e1a1b1918070503010305060000040103050702060402070106020400
def w233 : List Move := [5,10,14,8,9,2,11,0,1,2,3,0,10,14,2,7,13,8,5,8,2,13,10]
theorem receipt233 : within s233 23 := by
  refine ⟨w233, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s233 w233 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s242 : State := readSite 0x2b272b2a282a292425272b282a2728252426292526292624221f1c21201d231e1a1b1918060204000701040200030506050702060705030103000401
def w242 : List Move := [8,2,6,10,8,1,5,7,1,10,9,3,10,5,0,5,9,5,6,10,12,0,9]
theorem receipt242 : within s242 23 := by
  refine ⟨w242, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s242 w242 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s243 : State := readSite 0x2b272b2a282a292425272b282a2728252426292526292624221f1c21201d231e1a1b1918030107050605070200060204050600030402070103000401
def w243 : List Move := [12,8,2,8,11,13,0,1,2,8,1,3,13,8,12,8,6,5,1,8,9,10,8]
theorem receipt243 : within s243 23 := by
  refine ⟨w243, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s243 w243 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt208
end Fto.Construct23.Lift78.Part6
