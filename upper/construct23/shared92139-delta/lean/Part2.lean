import Fto.Model
namespace Fto.Construct23.SharedFinalTrial.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s55586 : State := readSite 0x2b2b2a2728272425242a2828272b2a252926262926292524221f2019231b211c1d1e1a18070104020605070200060204000401030301070506000305
def w55586 : List Move := [1,8,6,3,4,14,15,13,2,15,14,12,11,0,9,6,12,0,5,11,7,6,11]
theorem receipt55586 : within s55586 23 := by
  refine ⟨w55586, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s55586 w55586 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s55639 : State := readSite 0x2b2b2a2728272425242a2828272b2a252926262926292524221f2019231b211c1d1e1a18040207010300040105070206020400060301070506000305
def w55639 : List Move := [2,9,12,6,11,15,10,6,11,12,6,11,10,5,6,3,4,3,10,3,15,10,8]
theorem receipt55639 : within s55639 23 := by
  refine ⟨w55639, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s55639 w55639 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s57828 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070104020605070205060003020400060705030104010300
def w57828 : List Move := [9,5,14,12,2,15,11,14,4,9,3,4,3,1,11,7,11,14,11,8,10,13]
theorem receipt57828 : within s57828 23 := by
  refine ⟨w57828, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s57828 w57828 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s62696 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040006020401030005070206050600030705030104020701
def w62696 : List Move := [5,1,4,11,6,8,13,15,4,5,6,15,10,0,3,0,11,15,3,15,12,11]
theorem receipt62696 : within s62696 23 := by
  refine ⟨w62696, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s62696 w62696 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s65539 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040103000301070502070104020400060305060006050702
def w65539 : List Move := [10,5,3,12,11,2,15,12,10,15,1,8,12,11,14,0,7,6,3,14,3,2,6]
theorem receipt65539 : within s65539 23 := by
  refine ⟨w65539, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s65539 w65539 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s67249 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070104020301070505060003020400060401030007020605
def w67249 : List Move := [9,8,15,6,5,15,9,14,15,4,11,7,11,9,11,6,2,14,15,0,5,15,12]
theorem receipt67249 : within s67249 23 := by
  refine ⟨w67249, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s67249 w67249 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
#print axioms receipt55586
end Fto.Construct23.SharedFinalTrial.Part2
