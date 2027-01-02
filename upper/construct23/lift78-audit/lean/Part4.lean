import Fto.Model
namespace Fto.Construct23.Lift78.Part4
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s127 : State := readSite 0x2a28282b2b2a2626292a2b2728272729292625242425242523201c22211e1d1b1f1a1918030107050401030001040207000602040702060506000305
def w127 : List Move := [3,15,6,12,15,9,12,11,15,11,1,2,3,14,7,11,4,8,3,0,3,6,4]
theorem receipt127 : within s127 23 := by
  refine ⟨w127, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s127 w127 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s139 : State := readSite 0x2a2b2b28272a252526282b2a272827262425242926292429231f2021221d1e1c1a1b1918040207010602040002060507010300040600030503010705
def w139 : List Move := [3,15,9,4,7,6,15,12,7,5,6,8,4,6,12,3,5,12,0,6,12,7,3]
theorem receipt139 : within s139 23 := by
  refine ⟨w139, by decide +kernel, ⟨11, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s139 w139 j =
      solved (Fin.ofNat 60 (readSite (frameRow 11) j)) := by decide +kernel
  exact h i
def s140 : State := readSite 0x2a2b272827272426292a282b282a2b242625242526252929231f2021221d1e1c1a1b1918040006020300040102070104000305060702060503010705
def w140 : List Move := [14,5,4,7,1,3,6,4,11,7,3,10,13,12,6,11,6,12,2,3,15,4,6]
theorem receipt140 : within s140 23 := by
  refine ⟨w140, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s140 w140 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s144 : State := readSite 0x272b27282a2a2529292a2828272b2b2426262425262925241d202322211f1e1c1a1b1918060204000705030101040207000401030702060503050600
def w144 : List Move := [11,4,3,5,3,9,15,3,15,6,7,2,5,11,7,4,7,4,0,15,11,14,11]
theorem receipt144 : within s144 23 := by
  refine ⟨w144, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s144 w144 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s145 : State := readSite 0x272b27282a2a2529292a2828272b2b2426262425262925241d202322211f1e1c1a1b1918070206050401030000030506000602040705030104020701
def w145 : List Move := [11,6,7,1,7,13,11,7,11,4,3,0,1,15,3,6,3,6,2,11,15,12,15]
theorem receipt145 : within s145 23 := by
  refine ⟨w145, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s145 w145 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s146 : State := readSite 0x2a2a282b2b2b262624272727282a282929292524252624251d202322211f1e1c1a1b1918040103000705030102070104000602040600030507020605
def w146 : List Move := [15,13,12,3,14,7,10,15,3,4,15,2,12,15,12,3,12,5,15,4,1,6,15]
theorem receipt146 : within s146 23 := by
  refine ⟨w146, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s146 w146 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt127
end Fto.Construct23.Lift78.Part4
