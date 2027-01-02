import Fto.Model
namespace Fto.Construct23.Lift118.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s106 : State := readSite 0x282a2728272b2526242a2b27282b2a2624292629252429251f22211c1d20231e1b1a1918070104020605070200030506000602040705030104010300
def w106 : List Move := [3,6,4,3,6,11,8,12,10,12,9,12,0,12,2,4,14,4,1,4,7,14,7]
theorem receipt106 : within s106 23 := by
  refine ⟨w106, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s106 w106 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s112 : State := readSite 0x282a2728272b2526242a2b27282b2a2624292629252429251f22211c1d20231e1b1a1918060204000300040105030107010402070605070206000305
def w112 : List Move := [5,14,8,2,9,15,1,10,5,9,4,11,9,0,13,15,5,3,8,2,13,10,9]
theorem receipt112 : within s112 23 := by
  refine ⟨w112, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s112 w112 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s267 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918040103000605070205030107050600030701040206020400
def w267 : List Move := [9,0,9,14,0,10,0,3,0,2,3,5,9,10,15,4,2,4,5,10,5,10,13]
theorem receipt267 : within s267 23 := by
  refine ⟨w267, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s267 w267 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s268 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918060507020701040200040103050301070600030506020400
def w268 : List Move := [10,9,12,9,8,1,15,9,5,9,15,13,9,11,1,2,14,10,5,10,9,12,5]
theorem receipt268 : within s268 23 := by
  refine ⟨w268, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s268 w268 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s270 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918040006020701040202060507050600030401030007050301
def w270 : List Move := [3,0,10,13,2,5,6,13,0,13,4,10,15,2,12,1,5,15,2,0,1,10,13]
theorem receipt270 : within s270 23 := by
  refine ⟨w270, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s270 w270 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s271 : State := readSite 0x2b2a2a2728282925242b272a28272b242526262529262924221f1c21201d231e1a1b1918060003050400060200040103020605070701040207050301
def w271 : List Move := [10,0,5,15,10,0,2,9,4,1,4,8,2,13,14,3,9,10,1,5,3,5,10]
theorem receipt271 : within s271 23 := by
  refine ⟨w271, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s271 w271 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt106
end Fto.Construct23.Lift118.Part1
