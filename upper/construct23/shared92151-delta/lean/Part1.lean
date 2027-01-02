import Fto.Model
namespace Fto.Construct23.SharedStage3Trial.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s66481 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18060507020701040200040103020400060705030106000305
def w66481 : List Move := [15,14,2,8,14,3,0,2,8,13,8,12,6,9,10,1,10,1,12,10,9,14,5]
theorem receipt66481 : within s66481 23 := by
  refine ⟨w66481, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s66481 w66481 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s67457 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18030107050701040201030004020400060305060007020605
def w67457 : List Move := [4,11,1,8,2,1,13,0,7,10,7,11,5,9,5,1,0,1,7,12,15,2,8]
theorem receipt67457 : within s67457 23 := by
  refine ⟨w67457, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67457 w67457 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s74047 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18060003050300040105070206010705030602040004020701
def w74047 : List Move := [3,14,8,2,1,2,1,11,5,10,12,6,13,11,13,8,1,13,15,3,13,9,13]
theorem receipt74047 : within s74047 23 := by
  refine ⟨w74047, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74047 w74047 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s74133 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030004010400060205070206010705030305060004020701
def w74133 : List Move := [7,12,8,13,8,5,11,8,10,5,15,9,12,5,7,1,2,1,2,13,10,6,4]
theorem receipt74133 : within s74133 23 := by
  refine ⟨w74133, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74133 w74133 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s74251 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18030004010600030505070206000602040705030104020701
def w74251 : List Move := [15,11,5,15,8,1,10,13,9,12,2,6,15,5,9,4,0,14,0,13,1,10,1]
theorem receipt74251 : within s74251 23 := by
  refine ⟨w74251, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74251 w74251 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s74275 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18060003050300040100060204050702060705030104020701
def w74275 : List Move := [3,12,5,2,6,8,5,14,9,10,9,11,9,14,0,2,5,7,12,1,8,9,8]
theorem receipt74275 : within s74275 23 := by
  refine ⟨w74275, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s74275 w74275 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
#print axioms receipt66481
end Fto.Construct23.SharedStage3Trial.Part1
