import Fto.Model
namespace Fto.Construct23.SharedStage4Trial.Part0
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s21245 : State := readSite 0x28272b2a2728292925282b2a2b272a2629262424252426251d202322211f1e1c1a1b1918030506000701040201030004010705030602040007020605
def w21245 : List Move := [5,3,7,12,10,15,6,7,4,13,11,0,7,5,9,12,14,15,6,8,12,3,10]
theorem receipt21245 : within s21245 23 := by
  refine ⟨w21245, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s21245 w21245 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s45175 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918060003050701040202040006050702060401030003010705
def w45175 : List Move := [8,6,12,3,14,15,11,1,15,14,10,13,2,7,14,4,9,5,14,12,14,7,0]
theorem receipt45175 : within s45175 23 := by
  refine ⟨w45175, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s45175 w45175 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s66153 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18070104020300040102040006050600030301070506050702
def w66153 : List Move := [8,7,11,4,14,5,14,2,7,11,9,7,14,3,15,4,1,3,15,2,12,2,8]
theorem receipt66153 : within s66153 23 := by
  refine ⟨w66153, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s66153 w66153 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s83882 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18060507020305060000060204010402070300040107050301
def w83882 : List Move := [13,4,15,11,14,4,14,3,0,13,4,9,15,1,12,6,12,1,3,1,11,4,10]
theorem receipt83882 : within s83882 23 := by
  refine ⟨w83882, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s83882 w83882 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s88910 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000602040001070503000401030701040206050702
def w88910 : List Move := [13,12,3,14,3,4,9,7,4,8,13,9,11,7,10,12,11,5,14,11,12,15,8]
theorem receipt88910 : within s88910 23 := by
  refine ⟨w88910, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s88910 w88910 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s89155 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010301070502070104020400060600030506050702
def w89155 : List Move := [8,11,15,3,13,4,1,14,7,12,9,15,1,11,14,7,3,1,7,4,0,14,8]
theorem receipt89155 : within s89155 23 := by
  refine ⟨w89155, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s89155 w89155 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt21245
end Fto.Construct23.SharedStage4Trial.Part0
