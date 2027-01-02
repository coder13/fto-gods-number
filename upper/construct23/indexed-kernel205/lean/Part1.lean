import Fto.Model
namespace Fto.Construct23.Indexed205.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s200 : State := readSite 0x2a2b282a2827252429272b2b2a2728262524252629292624221d1c2120231f1e1a1b1918070206050300040102070104000602040600030503010705
def w200 : List Move := [5,8,9,5,0,7,11,2,0,5,6,8,9,0,9,3,4,0,7,10,1,5,8]
theorem receipt200 : within s200 23 := by
  refine ⟨w200, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s200 w200 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s261 : State := readSite 0x282b2a272827242925272b2b2a282a262524252629292624221f1c21201d231e1a1b1918060204000402070102060507050600030401030007050301
def w261 : List Move := [1,13,0,2,9,7,5,10,9,2,6,0,4,10,1,6,4,7,14,3,12,7,14]
theorem receipt261 : within s261 23 := by
  refine ⟨w261, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s261 w261 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s262 : State := readSite 0x282b2a272827242925272b2b2a282a262524252629292624221f1c21201d231e1a1b1918070206050300040100030506010705030402070104000602
def w262 : List Move := [2,5,10,6,9,15,2,0,5,1,3,7,4,9,6,9,10,0,5,8,9,8,10]
theorem receipt262 : within s262 23 := by
  refine ⟨w262, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s262 w262 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt200
end Fto.Construct23.Indexed205.Part1
