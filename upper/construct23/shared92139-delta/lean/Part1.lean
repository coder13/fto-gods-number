import Fto.Model
namespace Fto.Construct23.SharedFinalTrial.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s43342 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030107050401030002060507020701040602040006000305
def w43342 : List Move := [2,8,7,2,14,3,14,3,9,11,8,12,9,11,1,6,8,3,15,12,6,11,15]
theorem receipt43342 : within s43342 23 := by
  refine ⟨w43342, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43342 w43342 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s44160 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070104020602040001070503050600030401030007020605
def w44160 : List Move := [3,6,12,7,13,10,1,0,10,13,3,13,9,15,13,14,0,11,5,2,13,2,9]
theorem receipt44160 : within s44160 23 := by
  refine ⟨w44160, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s44160 w44160 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s45221 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030004010702060502070104050600030602040003010705
def w45221 : List Move := [2,9,12,10,15,12,14,10,11,15,0,2,7,3,12,14,3,1,4,3,12,6,10]
theorem receipt45221 : within s45221 23 := by
  refine ⟨w45221, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s45221 w45221 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s45430 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030506000602040002060507020701040300040103010705
def w45430 : List Move := [8,2,9,15,12,6,4,13,14,3,0,6,4,14,4,15,6,0,13,7,10,7,3]
theorem receipt45430 : within s45430 23 := by
  refine ⟨w45430, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s45430 w45430 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s45592 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918060003050602040001030004020605070402070103010705
def w45592 : List Move := [0,1,15,3,14,0,14,8,3,15,13,11,15,13,6,13,1,7,11,6,7,4,7]
theorem receipt45592 : within s45592 23 := by
  refine ⟨w45592, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s45592 w45592 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s53744 : State := readSite 0x2b2b2a2728272425242a2828272b2a252926262926292524221f2019231b211c1d1e1a18030004010605070200030506010402070301070504000602
def w53744 : List Move := [5,1,2,15,3,14,15,13,15,6,4,14,11,5,1,11,14,12,9,12,11,13,7]
theorem receipt53744 : within s53744 23 := by
  refine ⟨w53744, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s53744 w53744 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
#print axioms receipt43342
end Fto.Construct23.SharedFinalTrial.Part1
