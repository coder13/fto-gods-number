import Fto.Model
namespace Fto.Construct23.SharedTrial.Part12
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s82076 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010705030100030506020605070402070106020400
def w82076 : List Move := [6,11,1,2,13,8,9,10,12,10,7,5,6,8,10,8,3,9,12,5,14,5,1]
theorem receipt82076 : within s82076 23 := by
  refine ⟨w82076, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s82076 w82076 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s82175 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000300040105030107020605070701040206020400
def w82175 : List Move := [2,8,11,5,11,15,5,15,4,15,12,15,2,6,5,5,11,9,3,14,12,11,14]
theorem receipt82175 : within s82175 23 := by
  refine ⟨w82175, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s82175 w82175 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s82940 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18040006020402070105030107020605070300040103050600
def w82940 : List Move := [3,15,9,10,1,2,0,12,5,11,13,11,13,15,10,5,14,10,1,8,10,11,1]
theorem receipt82940 : within s82940 23 := by
  refine ⟨w82940, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s82940 w82940 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s83030 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030004010602040001070503020605070402070103050600
def w83030 : List Move := [2,8,11,15,2,9,11,4,14,3,4,3,13,4,3,0,5,12,7,14,3,0,4]
theorem receipt83030 : within s83030 23 := by
  refine ⟨w83030, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s83030 w83030 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s83930 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18030506000605070200060204010300040402070107050301
def w83930 : List Move := [3,12,0,9,11,9,13,1,3,0,9,7,12,9,8,4,1,13,1,4,0,2,1]
theorem receipt83930 : within s83930 23 := by
  refine ⟨w83930, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s83930 w83930 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s85422 : State := readSite 0x2b2b2a2728272926262a2828272b2a242925252624292425221f2019231b211c1d1e1a18060204000305060005070206010402070301070503000401
def w85422 : List Move := [7,11,13,2,9,5,3,13,1,0,2,14,3,10,5,9,11,0,14,0,5,2,11]
theorem receipt85422 : within s85422 23 := by
  refine ⟨w85422, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s85422 w85422 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
#print axioms receipt82076
end Fto.Construct23.SharedTrial.Part12
