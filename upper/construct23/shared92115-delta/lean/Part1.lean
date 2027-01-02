import Fto.Model
namespace Fto.Construct23.SharedTrial.Part1
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s38730 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070206050705030100030506020400060402070103000401
def w38730 : List Move := [15,6,1,5,8,13,10,13,9,3,15,12,3,14,13,1,5,2,9,15,13,1]
theorem receipt38730 : within s38730 23 := by
  refine ⟨w38730, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38730 w38730 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s38736 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070503010602040005060003050702060402070103000401
def w38736 : List Move := [15,12,6,8,10,1,0,9,14,5,9,5,15,1,3,5,1,13,1,0,5,15,6]
theorem receipt38736 : within s38736 23 := by
  refine ⟨w38736, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38736 w38736 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s38882 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070206050705030102070104050600030400060203000401
def w38882 : List Move := [1,5,4,11,5,7,2,6,4,11,13,3,6,11,4,6,13,15,6,4,5,8]
theorem receipt38882 : within s38882 23 := by
  refine ⟨w38882, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s38882 w38882 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s39370 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070503010602040002060507050600030401030004020701
def w39370 : List Move := [1,13,15,11,15,8,14,1,3,4,11,13,12,15,12,6,12,9,12,3,9,2,7]
theorem receipt39370 : within s39370 23 := by
  refine ⟨w39370, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s39370 w39370 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s40594 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918030004010602040002060507050301070305060007010402
def w40594 : List Move := [14,15,1,13,0,10,0,12,8,1,12,3,8,3,8,13,10,5,0,7,13,9,14]
theorem receipt40594 : within s40594 23 := by
  refine ⟨w40594, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s40594 w40594 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s40608 : State := readSite 0x28272b2a2728262525282b2a2b272a2425292629292426241d202322211f1e1c1a1b1918070206050602040000040103050600030705030107010402
def w40608 : List Move := [3,6,2,8,1,10,5,11,1,3,10,12,9,10,8,12,0,1,10,12,15,10,0]
theorem receipt40608 : within s40608 23 := by
  refine ⟨w40608, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s40608 w40608 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
#print axioms receipt38730
end Fto.Construct23.SharedTrial.Part1
