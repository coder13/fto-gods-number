import Fto.Model
namespace Fto.Construct23.Index307.Part14
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s8108 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050402070105030107000602040300040106050702
def w8108 : List Move := [7,9,5,0,9,11,2,1,8,4,8,6,10,9,8,15,1,10,0,13,8,11]
theorem receipt8108 : within s8108 23 := by
  refine ⟨w8108, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8108 w8108 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s8296 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030107050305060000060204010300040701040206050702
def w8296 : List Move := [5,10,1,4,5,0,10,5,8,3,5,6,10,15,13,8,5,2,13,11,4,9,5]
theorem receipt8296 : within s8296 23 := by
  refine ⟨w8296, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8296 w8296 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s8305 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070503010300040105060003000602040701040206050702
def w8305 : List Move := [1,4,6,15,11,15,12,8,11,5,15,13,1,15,14,13,11,15,3,15,11,4]
theorem receipt8305 : within s8305 23 := by
  refine ⟨w8305, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8305 w8305 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s8314 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010305060005030107000602040701040206050702
def w8314 : List Move := [14,7,4,6,4,10,15,1,11,14,10,3,15,2,12,7,8,11,6,3,12,1,4]
theorem receipt8314 : within s8314 23 := by
  refine ⟨w8314, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8314 w8314 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s8326 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000305060005030107020400060701040206050702
def w8326 : List Move := [13,1,13,11,13,10,15,8,10,0,4,3,6,8,1,13,11,10,8,5,0,9,2]
theorem receipt8326 : within s8326 23 := by
  refine ⟨w8326, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8326 w8326 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s8400 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918040103000705030105060003020701040400060206050702
def w8400 : List Move := [2,1,5,8,10,13,3,15,2,9,3,0,12,13,10,13,1,15,11,9]
theorem receipt8400 : within s8400 23 := by
  refine ⟨w8400, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8400 w8400 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt8108
end Fto.Construct23.Index307.Part14
