import Fto.Model
namespace Fto.Construct23.Lift78.Part8
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s255 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918040103000705030105060003020701040400060206050702
def w255 : List Move := [12,9,14,3,12,7,6,8,11,7,11,2,12,11,9,15,6,9,4,7,6,7]
theorem receipt255 : within s255 23 := by
  refine ⟨w255, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s255 w255 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s256 : State := readSite 0x27282a2b282a292425272b282a272b252426292526292624221f1c21201d231e1a1b1918060003050701040201030004050301070400060206050702
def w256 : List Move := [12,9,12,15,6,7,14,3,8,3,15,2,11,12,9,15,6,9,12,6,15,12]
theorem receipt256 : within s256 23 := by
  refine ⟨w256, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s256 w256 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s264 : State := readSite 0x2b2b272a28282925242b272a28272a242526262529262924221f1c21201d231e1a1b1918060507020600030505030107010300040402070106020400
def w264 : List Move := [2,12,3,4,15,8,15,4,15,14,13,15,9,14,15,12,7,3,9,3,14,15,3]
theorem receipt264 : within s264 23 := by
  refine ⟨w264, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s264 w264 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s276 : State := readSite 0x282b272a2b2b2629262a2827272a28262929242425242525221f1c21201d231e1a1b1918060204000605070201070503010402070305060003000401
def w276 : List Move := [14,3,14,3,13,6,11,7,6,2,15,5,14,12,15,4,8,6,2,4,7,4,3]
theorem receipt276 : within s276 23 := by
  refine ⟨w276, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s276 w276 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s281 : State := readSite 0x282a2b27272a2529242b282a2b2728262425292526262429221f1c21201d231e1a1b1918060003050705030102070104020400060605070204010300
def w281 : List Move := [12,3,15,1,14,15,11,7,11,4,0,10,9,15,14,12,14,3,9,11,15,6,12]
theorem receipt281 : within s281 23 := by
  refine ⟨w281, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s281 w281 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s295 : State := readSite 0x2a2b28272b2a2924262b272828272a2425262529292625241d23201c22211b1a1f1e1918030506000705030101030004020400060402070107020605
def w295 : List Move := [2,7,4,14,11,6,0,11,12,15,8,3,14,12,6,15,2,4,15,4,11,13,6]
theorem receipt295 : within s295 23 := by
  refine ⟨w295, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s295 w295 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
#print axioms receipt255
end Fto.Construct23.Lift78.Part8
