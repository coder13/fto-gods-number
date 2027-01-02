import Fto.Model
namespace Fto.Construct23.SharedTrial.Part8
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s68562 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18040006020305060005070206000401030402070103010705
def w68562 : List Move := [2,5,9,3,14,11,4,3,15,0,11,7,10,13,15,12,7,14,9,12,15,14,9]
theorem receipt68562 : within s68562 23 := by
  refine ⟨w68562, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s68562 w68562 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s68808 : State := readSite 0x2b2b2a2728272524242a2828272b2a262426262929252925221f2019231b211c1d1e1a18060507020401030005060003010402070400060203010705
def w68808 : List Move := [5,1,10,7,6,4,6,15,8,4,3,8,10,3,9,15,4,7,14,15,1,4,7]
theorem receipt68808 : within s68808 23 := by
  refine ⟨w68808, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s68808 w68808 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s69385 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18070206050400060205060003010402070705030104010300
def w69385 : List Move := [1,8,11,15,14,7,10,1,12,7,12,8,9,7,12,1,3,10,4,11,6,3,6]
theorem receipt69385 : within s69385 23 := by
  refine ⟨w69385, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s69385 w69385 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s70368 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18070206050402070101070503050600030300040106020400
def w70368 : List Move := [1,0,14,12,7,5,6,0,6,7,6,8,3,15,11,12,8,10,5,6,15,3,15]
theorem receipt70368 : within s70368 23 := by
  refine ⟨w70368, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s70368 w70368 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s70471 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18070503010300040105070206050600030402070106020400
def w70471 : List Move := [2,8,15,2,6,11,14,9,14,3,4,13,14,10,15,11,14,4,9,4,10,15,6]
theorem receipt70471 : within s70471 23 := by
  refine ⟨w70471, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s70471 w70471 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s71309 : State := readSite 0x2b2b2a2728272426252a2828272b2a262629252529242429221f2019231b211c1d1e1a18060507020300040100060204010402070705030103050600
def w71309 : List Move := [1,8,7,11,15,14,10,1,7,4,8,9,7,12,1,10,6,3,6,7,4,15]
theorem receipt71309 : within s71309 23 := by
  refine ⟨w71309, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s71309 w71309 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt68562
end Fto.Construct23.SharedTrial.Part8
