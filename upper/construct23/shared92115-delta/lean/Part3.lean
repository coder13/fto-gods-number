import Fto.Model
namespace Fto.Construct23.SharedTrial.Part3
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s41915 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030004010600030505030107020701040605070204000602
def w41915 : List Move := [2,5,4,15,3,13,3,14,3,7,10,11,5,9,4,7,3,10,6,15,14,3,0]
theorem receipt41915 : within s41915 23 := by
  refine ⟨w41915, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s41915 w41915 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s42493 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030107050701040200040103020400060305060006050702
def w42493 : List Move := [3,14,0,9,13,8,10,7,9,11,8,2,12,7,5,8,10,4,9,0,15]
theorem receipt42493 : within s42493 23 := by
  refine ⟨w42493, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s42493 w42493 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s42654 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030506000705030102040006020701040300040106050702
def w42654 : List Move := [14,4,15,9,8,9,13,8,13,7,10,11,0,5,2,13,3,0,2,14,5,4,10]
theorem receipt42654 : within s42654 23 := by
  refine ⟨w42654, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s42654 w42654 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s43392 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070206050602040002070104000401030705030106000305
def w43392 : List Move := [6,4,2,9,10,13,0,11,0,6,5,7,13,3,9,2,8,3,4,9,8,2,9]
theorem receipt43392 : within s43392 23 := by
  refine ⟨w43392, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43392 w43392 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s43395 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070104020702060500060204000401030705030106000305
def w43395 : List Move := [14,4,2,4,5,2,8,10,0,7,5,14,8,5,0,10,6,4,5,9,5,11,0]
theorem receipt43395 : within s43395 23 := by
  refine ⟨w43395, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43395 w43395 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s43426 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030004010602040002060507020701040705030106000305
def w43426 : List Move := [2,1,12,6,15,10,14,3,9,6,3,8,14,3,6,13,15,8,3,14,5,15,14]
theorem receipt43426 : within s43426 23 := by
  refine ⟨w43426, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s43426 w43426 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
#print axioms receipt41915
end Fto.Construct23.SharedTrial.Part3
