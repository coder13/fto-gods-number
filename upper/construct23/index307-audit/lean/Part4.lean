import Fto.Model
namespace Fto.Construct23.Index307.Part4
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s1677 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050300040105030107020701040600030506020400
def w1677 : List Move := [9,2,12,13,10,13,15,8,5,1,7,10,6,13,2,1,0,11,5,9,3,0]
theorem receipt1677 : within s1677 23 := by
  refine ⟨w1677, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1677 w1677 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s1917 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020300040100030506020605070301070506020400
def w1917 : List Move := [9,5,1,10,1,11,13,15,5,10,4,13,3,8,5,2,12,2,8,13,2,6,0]
theorem receipt1917 : within s1917 23 := by
  refine ⟨w1917, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s1917 w1917 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s2125 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918060507020400060202070104010300040705030103050600
def w2125 : List Move := [3,6,4,6,12,15,2,12,8,3,13,11,14,4,1,13,15,14,7,12,0,14,12]
theorem receipt2125 : within s2125 23 := by
  refine ⟨w2125, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s2125 w2125 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s2188 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050401030000060204010402070705030103050600
def w2188 : List Move := [8,1,2,7,9,10,9,13,10,7,14,1,10,1,15,8,2,9,0,9,3,9,4]
theorem receipt2188 : within s2188 23 := by
  refine ⟨w2188, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s2188 w2188 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s2403 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070206050301070500060204000401030701040203050600
def w2403 : List Move := [13,9,5,10,9,4,3,9,10,0,11,10,9,2,8,1,6,8,1,11,4,9,5]
theorem receipt2403 : within s2403 23 := by
  refine ⟨w2403, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s2403 w2403 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s2624 : State := readSite 0x28272b2a2728242526282b2a2b272a2625242929242529261d202322211f1e1c1a1b1918070104020602040005030107010300040605070203050600
def w2624 : List Move := [3,7,3,6,12,6,5,11,8,6,10,0,11,7,1,14,7,12,6,4,11,10,15]
theorem receipt2624 : within s2624 23 := by
  refine ⟨w2624, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s2624 w2624 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
#print axioms receipt1677
end Fto.Construct23.Index307.Part4
