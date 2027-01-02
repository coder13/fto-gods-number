import Fto.Model
namespace Fto.Construct23.SharedTrial.Part4
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s43457 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918040006020300040102070104050702060705030106000305
def w43457 : List Move := [7,14,9,4,5,10,0,5,0,9,14,15,8,12,11,0,13,12,0,2,5,8,5]
theorem receipt43457 : within s43457 23 := by
  refine ⟨w43457, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43457 w43457 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s43644 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918040006020705030100040103050702060402070106000305
def w43644 : List Move := [7,6,1,2,1,0,9,8,11,6,8,4,9,10,7,11,5,6,13,1,8,9,10]
theorem receipt43644 : within s43644 23 := by
  refine ⟨w43644, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43644 w43644 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s43652 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070503010401030002040006050702060402070106000305
def w43652 : List Move := [12,6,13,9,5,15,13,11,10,13,0,3,8,5,8,12,5,15,13,9,0,5,12]
theorem receipt43652 : within s43652 23 := by
  refine ⟨w43652, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43652 w43652 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s44091 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918060204000702060501030004020701040301070506000305
def w44091 : List Move := [14,7,14,13,10,5,0,10,13,3,0,13,14,8,2,14,10,6,9,3,0,10,9]
theorem receipt44091 : within s44091 23 := by
  refine ⟨w44091, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s44091 w44091 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s44618 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918060003050602040002070104050301070300040107020605
def w44618 : List Move := [12,11,0,5,9,0,14,5,8,1,5,12,6,9,15,2,8,6,5,11,1,0,9]
theorem receipt44618 : within s44618 23 := by
  refine ⟨w44618, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s44618 w44618 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s45514 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030004010602040002060507050600030402070103010705
def w45514 : List Move := [2,0,7,10,11,12,0,7,14,7,11,1,2,4,1,12,7,3,0,11,6,3,15]
theorem receipt45514 : within s45514 23 := by
  refine ⟨w45514, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s45514 w45514 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
#print axioms receipt43457
end Fto.Construct23.SharedTrial.Part4
