import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part2
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s120 : State := readSite 0x2a2728272b282929252b272a2b2a282429242525262426261f22211c1d20231e1b1a1918060003050602040001040207020605070301070503000401
def w120 : List Move := [6,12,15,10,11,14,0,12,14,13,11,12,11,7,10,6,4,5,7,2,3,12,7]
theorem receipt120 : within s120 23 := by
  refine ⟨w120, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s120 w120 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s121 : State := readSite 0x2a2728272b282929252b272a2b2a282429242525262426261f22211c1d20231e1b1a1918060003050400060205070206000401030705030104020701
def w121 : List Move := [12,7,12,10,15,14,15,1,3,8,11,15,4,6,15,5,3,1,15,3,8,4,11]
theorem receipt121 : within s121 23 := by
  refine ⟨w121, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s121 w121 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s129 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918030107050300040102040006000305060702060507010402
def w129 : List Move := [11,12,3,14,8,15,12,15,8,3,1,5,7,11,14,11,9,13,6,12,6,3,4]
theorem receipt129 : within s129 23 := by
  refine ⟨w129, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s129 w129 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s130 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918040103000600030505030107010402070605070204000602
def w130 : List Move := [6,11,4,10,1,7,4,7,4,5,9,4,3,12,6,12,9,15,11,15,5,7,4]
theorem receipt130 : within s130 23 := by
  refine ⟨w130, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s130 w130 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
def s132 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918070206050301070501040207020400060300040106000305
def w132 : List Move := [13,0,9,2,1,15,10,1,3,1,12,2,5,6,2,1,0,10,0,13,14,7]
theorem receipt132 : within s132 23 := by
  refine ⟨w132, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s132 w132 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s133 : State := readSite 0x282b2b27272b242426282a2a27282a25252924292926252623201c22211e1d1b1f1a1918040006020401030005030107010402070605070206000305
def w133 : List Move := [3,4,7,9,14,7,4,14,11,2,9,4,3,1,0,3,13,12,11,7,14,11,15]
theorem receipt133 : within s133 23 := by
  refine ⟨w133, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s133 w133 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
#print axioms receipt120
end Fto.Construct23.Batch0911b0b0b159.Part2
