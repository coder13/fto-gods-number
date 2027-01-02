import Fto.Model
namespace Fto.Construct23.Batch0911b0b0b159.Part8
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s384 : State := readSite 0x2b2b2a272b27252629272a2a282828262425292624252924201d1c211f23191e221b1a18070206050400060201030004050301070701040203050600
def w384 : List Move := [0,10,1,5,8,13,10,15,4,11,6,0,9,5,8,3,10,9,4,2,0,2]
theorem receipt384 : within s384 23 := by
  refine ⟨w384, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s384 w384 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s386 : State := readSite 0x2a282b28272b2625252a2728272b2a292929262426242425201d1c211f23191e221b1a18060003050602040005070206050301070402070104010300
def w386 : List Move := [6,4,15,5,4,11,9,4,15,1,11,7,6,5,14,3,7,2,8,4,7,6,4]
theorem receipt386 : within s386 23 := by
  refine ⟨w386, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s386 w386 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s388 : State := readSite 0x272a282b282a262525282b272a272b292929262426242425201d1c211f23191e221b1a18030506000401030001070503050702060402070106020400
def w388 : List Move := [4,15,11,1,14,8,14,12,14,5,3,15,10,6,4,11,14,3,7,10,15,13,6]
theorem receipt388 : within s388 23 := by
  refine ⟨w388, by decide +kernel, ⟨7, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s388 w388 j =
      solved (Fin.ofNat 60 (readSite (frameRow 7) j)) := by decide +kernel
  exact h i
def s390 : State := readSite 0x2b2b2a272b27252529272a2a2828282624252926262429241f1d1c211923201e221b1a18070503010702060502070104000305060401030004000602
def w390 : List Move := [13,10,13,6,1,13,15,0,2,0,4,9,2,14,9,13,2,7,13,1,10,1,15]
theorem receipt390 : within s390 23 := by
  refine ⟨w390, by decide +kernel, ⟨1, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s390 w390 j =
      solved (Fin.ofNat 60 (readSite (frameRow 1) j)) := by decide +kernel
  exact h i
def s391 : State := readSite 0x272a282b282a262424282b272b2a272929292524252626251f1d1c211923201e221b1a18040207010702060500060204050301070600030504010300
def w391 : List Move := [7,9,14,10,11,6,7,3,6,0,3,12,13,3,10,6,9,11,4,3,15,6,7]
theorem receipt391 : within s391 23 := by
  refine ⟨w391, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s391 w391 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
def s394 : State := readSite 0x2a282b28272b2624242a27282a272b2929292524252626251f1d1c211923201e221b1a18060507020400060200030506020701040301070504010300
def w394 : List Move := [5,10,0,10,13,12,0,9,3,14,2,8,1,8,4,2,5,9,14,8,11,0,2]
theorem receipt394 : within s394 23 := by
  refine ⟨w394, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s394 w394 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
#print axioms receipt384
end Fto.Construct23.Batch0911b0b0b159.Part8
