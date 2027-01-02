import Fto.Model
namespace Fto.Construct23.SharedStage3Trial.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s19974 : State := readSite 0x28272b2a2728292925282b2a2b272a2629262424252426251d202322211f1e1c1a1b1918070104020705030102040006000401030600030506050702
def w19974 : List Move := [4,11,8,5,9,7,10,0,4,8,13,11,6,5,8,2,0,9,13,9,4,11,8]
theorem receipt19974 : within s19974 23 := by
  refine ⟨w19974, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s19974 w19974 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s25251 : State := readSite 0x28272b2a2728252526282b2a2b272a2926262524292924241d202322211f1e1c1a1b1918070206050701040200060204010705030300040103050600
def w25251 : List Move := [4,11,5,0,1,8,10,8,14,4,10,6,13,15,13,9,13,15,12,9,8,13,0]
theorem receipt25251 : within s25251 23 := by
  refine ⟨w25251, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s25251 w25251 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s30817 : State := readSite 0x28272b2a2728252526282b2a2b272a2926262524292924241d202322211f1e1c1a1b1918070104020301070500040103050600030602040006050702
def w30817 : List Move := [7,3,8,12,1,10,5,9,0,1,5,7,3,1,5,15,10,15,10,15,9,0,9]
theorem receipt30817 : within s30817 23 := by
  refine ⟨w30817, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s30817 w30817 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s63624 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040006020605070200040103050301070305060007010402
def w63624 : List Move := [4,6,1,5,9,5,7,9,0,13,2,4,6,5,2,8,5,10,15,12,0,1,4]
theorem receipt63624 : within s63624 23 := by
  refine ⟨w63624, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s63624 w63624 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s64589 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18060507020600030501030004010402070705030104000602
def w64589 : List Move := [12,6,8,1,2,13,3,5,2,9,6,4,2,7,5,2,13,2,13,1,15,10,7]
theorem receipt64589 : within s64589 23 := by
  refine ⟨w64589, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s64589 w64589 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s65948 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18030506000401030002040006050301070701040206050702
def w65948 : List Move := [4,3,2,1,2,6,2,5,0,6,15,13,1,4,2,0,14,15,9,2,1,10]
theorem receipt65948 : within s65948 23 := by
  refine ⟨w65948, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s65948 w65948 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
#print axioms receipt19974
end Fto.Construct23.SharedStage3Trial.Part0
