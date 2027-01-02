import Fto.Model
namespace Fto.Construct23.Lift78.Part12
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192
def s397 : State := readSite 0x28272b2a2b2a2429252b282a2827272926262524252926241923201c1e211d1f221b1a18060003050402070100040103000602040605070207050301
def w397 : List Move := [3,12,15,11,13,3,12,7,6,2,5,1,6,12,14,7,4,7,0,12,6,7,3]
theorem receipt397 : within s397 23 := by
  refine ⟨w397, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s397 w397 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s408 : State := readSite 0x272b282a2b2a2629292b282a2827272425262525242926241923201f1e1c1d21221b1a18060003050605070205030107000602040402070103000401
def w408 : List Move := [10,1,8,2,9,3,13,8,9,10,12,11,14,13,0,5,15,13,2,9,2,8,10]
theorem receipt408 : within s408 23 := by
  refine ⟨w408, by decide +kernel, ⟨3, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s408 w408 j =
      solved (Fin.ofNat 60 (readSite (frameRow 3) j)) := by decide +kernel
  exact h i
def s421 : State := readSite 0x2a2a272b2a2b2426262b2727282828292929242524252526211c19221b231d1f201e1a18060003050702060501040207010300040301070504000602
def w421 : List Move := [14,2,14,0,12,7,12,11,15,11,15,13,11,4,3,15,9,3,15,4,14,0,11]
theorem receipt421 : within s421 23 := by
  refine ⟨w421, by decide +kernel, ⟨8, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s421 w421 j =
      solved (Fin.ofNat 60 (readSite (frameRow 8) j)) := by decide +kernel
  exact h i
def s422 : State := readSite 0x2a2a272b2a2b2426262b2727282828292929242524252526211c19221b231d1f201e1a18040103000301070500030506010402070400060207020605
def w422 : List Move := [13,8,6,0,2,5,8,10,0,7,13,7,8,9,8,5,7,12,13,1,8,10,8]
theorem receipt422 : within s422 23 := by
  refine ⟨w422, by decide +kernel, ⟨2, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s422 w422 j =
      solved (Fin.ofNat 60 (readSite (frameRow 2) j)) := by decide +kernel
  exact h i
def s424 : State := readSite 0x2a2a272b2a2b2425252b27272828282929292625262424261b1c19221d23211f201e1a18030107050702060501040207000305060401030004000602
def w424 : List Move := [3,4,6,8,11,7,11,14,12,0,3,0,4,6,15,8,4,15,6,15,14,11,5]
theorem receipt424 : within s424 23 := by
  refine ⟨w424, by decide +kernel, ⟨6, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s424 w424 j =
      solved (Fin.ofNat 60 (readSite (frameRow 6) j)) := by decide +kernel
  exact h i
def s425 : State := readSite 0x2a2a272b2a2b2425252b27272828282929292625262424261b1c19221d23211f201e1a18030107050400060200030506010402070300040106050702
def w425 : List Move := [3,12,14,7,4,0,12,3,15,0,4,0,4,11,0,11,14,15,11,7,14,12,2]
theorem receipt425 : within s425 23 := by
  refine ⟨w425, by decide +kernel, ⟨10, ?_⟩⟩
  funext i
  have h : ∀ j : Site, run s425 w425 j =
      solved (Fin.ofNat 60 (readSite (frameRow 10) j)) := by decide +kernel
  exact h i
#print axioms receipt397
end Fto.Construct23.Lift78.Part12
