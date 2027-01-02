import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part10
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s406 : State := readSite 0x2a2a2a2b27272926292827282b2b282424292426262525251923201c1e211d1f221b1a18030506000402070105030107020605070400060203000401
def w406 : List Move := [9,10,4,11,13,1,5,2,0,4,10,15,1,13,1,12,13,3,8,1,5,9,5]
theorem receipt406 : within s406 23 := by
  refine ⟨w406, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s406 w406 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s407 : State := readSite 0x282b2728282a2524242a2b2b272a272625262929252924261923201c1e211d1f221b1a18060204000301070501040207050702060600030504010300
def w407 : List Move := [10,7,5,1,3,9,13,8,9,4,14,13,2,7,13,2,8,13,2,5,1,10,4]
theorem receipt407 : within s407 23 := by
  refine ⟨w407, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s407 w407 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s420 : State := readSite 0x2a2a2728272a29262428272b2b2b282424292926252525261922211c1e201d1f231b1a18040207010602040005030107050600030401030007020605
def w420 : List Move := [11,9,12,14,2,14,7,4,7,4,2,12,7,9,8,15,14,7,9,12,14,11,7]
theorem receipt420 : within s420 23 := by
  refine ⟨w420, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s420 w420 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s426 : State := readSite 0x272a28272b28292629272a2b2b2a282626252925252424241d22201b1f191c23211e1a18070104020702060501030004010705030602040003050600
def w426 : List Move := [14,4,7,12,10,3,6,3,1,14,8,5,15,3,15,6,12,11,7,0,12,1,3]
theorem receipt426 : within s426 23 := by
  refine ⟨w426, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s426 w426 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s427 : State := readSite 0x272a28272b28292629272a2b2b2a282626252925252424241d22201b1f191c23211e1a18070503010602040000040103020701040605070203050600
def w427 : List Move := [14,11,7,10,1,4,11,15,12,3,8,12,7,5,6,0,14,12,14,15,1,3,14]
theorem receipt427 : within s427 23 := by
  refine ⟨w427, by decide +kernel, ⟨5, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s427 w427 j =
      solved (Fin.ofNat 60 (readSite (frameRow 5) j)) := by decide +kernel
  exact h i
def s428 : State := readSite 0x2b2b2b2827272525242a272a28282a2429292624262926251d22201b1f191c23211e1a18040006020701040202060507050600030401030007050301
def w428 : List Move := [4,15,14,0,1,7,11,15,12,10,15,6,4,7,6,0,15,12,14,13,14,2,11]
theorem receipt428 : within s428 23 := by
  refine ⟨w428, by decide +kernel, ⟨9, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s428 w428 j =
      solved (Fin.ofNat 60 (readSite (frameRow 9) j)) := by decide +kernel
  exact h i
#print axioms receipt406
end Fto.Construct23.Batch0911b0b0b159.Part10
