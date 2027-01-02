import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part9
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s395 : State := readSite 0x2a2a2b2a27282926262827272b2b282424292526292525241923201c1e211d1f221b1a18040207010702060505060003010705030300040106020400
def w395 : List Move := [15,2,6,12,9,6,12,15,12,14,5,12,7,14,13,15,11,15,13,0,3,6]
theorem receipt395 : within s395 23 := by
  refine ⟨w395, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s395 w395 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s396 : State := readSite 0x2a2a2b2a27282926262827272b2b282424292526292525241923201c1e211d1f221b1a18060204000701040205030107050702060401030003050600
def w396 : List Move := [3,4,3,15,12,9,15,11,2,11,1,11,15,3,6,0,4,11,1,12,6,11,0]
theorem receipt396 : within s396 23 := by
  refine ⟨w396, by decide +kernel, ⟨0, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s396 w396 j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i
def s399 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18040103000305060005070206050301070701040206020400
def w399 : List Move := [3,15,5,4,11,12,11,10,6,4,2,7,6,13,7,3,7,1,14,7,14,13,15]
theorem receipt399 : within s399 23 := by
  refine ⟨w399, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s399 w399 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s400 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18060003050301070501030004020701040702060506020400
def w400 : List Move := [7,6,3,15,14,10,12,8,14,11,9,4,6,11,2,13,11,14,12,6,0,14,3]
theorem receipt400 : within s400 23 := by
  refine ⟨w400, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s400 w400 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s401 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18040103000705030100060204010402070702060503050600
def w401 : List Move := [10,12,3,7,11,15,3,8,11,9,3,4,11,7,11,15,2,13,12,11,0,3,14]
theorem receipt401 : within s401 23 := by
  refine ⟨w401, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s401 w401 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
def s402 : State := readSite 0x2a2a2a2b27272425262827282b2b282926252524292629241923201c1e211d1f221b1a18030506000602040005030107020701040605070203000401
def w402 : List Move := [5,0,1,10,12,7,1,0,5,12,9,7,1,2,7,13,3,10,13,10,1,8,2]
theorem receipt402 : within s402 23 := by
  refine ⟨w402, by decide +kernel, ⟨4, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s402 w402 j =
      solved (Fin.ofNat 60 (readSite (frameRow 4) j)) := by decide +kernel
  exact h i
#print axioms receipt395
end Fto.Construct23.Batch0911b0b0b159.Part9
