import Fto.Model
namespace Fto.Construct23.Index307.Part13
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s6711 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000600030500040103020605070301070507010402
def w6711 : List Move := [5,15,14,3,1,12,7,4,11,14,1,8,1,5,7,14,11,13,3,4,7,11]
theorem receipt6711 : within s6711 23 := by
  refine ⟨w6711, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6711 w6711 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s6718 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030004010602040000030506020605070301070507010402
def w6718 : List Move := [12,11,15,6,3,7,12,8,13,3,8,10,7,11,14,15,11,0,11,12,0,6,11]
theorem receipt6718 : within s6718 23 := by
  refine ⟨w6718, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s6718 w6718 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s7040 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060003050605070205030107020701040300040104000602
def w7040 : List Move := [9,13,15,9,5,15,9,10,1,8,11,10,8,10,5,6,0,5,0,13,15,11,9]
theorem receipt7040 : within s7040 23 := by
  refine ⟨w7040, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s7040 w7040 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s7769 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030506000301070500060204010402070401030006050702
def w7769 : List Move := [12,15,6,3,14,0,14,10,6,3,5,15,12,14,15,12,8,2,14,12,13,11,15]
theorem receipt7769 : within s7769 23 := by
  refine ⟨w7769, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s7769 w7769 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s7789 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918030107050701040205060003000401030602040006050702
def w7789 : List Move := [12,6,4,1,11,8,12,3,12,6,10,15,2,8,12,14,7,1,7,14,7,4,7]
theorem receipt7789 : within s7789 23 := by
  refine ⟨w7789, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s7789 w7789 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s8052 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060204000401030005060003010402070705030106050702
def w8052 : List Move := [3,1,15,5,15,14,4,6,4,1,7,4,11,15,13,6,8,3,14,3,9,11]
theorem receipt8052 : within s8052 23 := by
  refine ⟨w8052, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s8052 w8052 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
#print axioms receipt6711
end Fto.Construct23.Index307.Part13
