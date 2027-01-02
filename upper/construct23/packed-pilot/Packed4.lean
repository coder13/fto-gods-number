import Fto.Sliced
namespace Fto.Construct23.PackedPilot
open Fto.Sliced
set_option maxHeartbeats 80000000
set_option maxRecDepth 8192
def BStart : Rows
  | 0 => 0x00020201
  | 1 => 0x04070604
  | 2 => 0x02050000
  | 3 => 0x06060403
  | 4 => 0x01000501
  | 5 => 0x03060307
  | 6 => 0x05050002
  | 7 => 0x07030604
  | 8 => 0x04030406
  | 9 => 0x01010000
  | 10 => 0x07040304
  | 11 => 0x02000102
  | 12 => 0x07070707
  | 13 => 0x05020105
  | 14 => 0x06040306
  | 15 => 0x02010502
  | 16 => 0x01000205
  | 17 => 0x04040703
  | 18 => 0x00020500
  | 19 => 0x03060606
  | 20 => 0x05050201
  | 21 => 0x03070403
  | 22 => 0x00010105
  | 23 => 0x06030707
  | 24 => 0x18181818
  | 25 => 0x19191919
  | 26 => 0x1a1a1a1a
  | 27 => 0x1b1b1b1b
  | 28 => 0x1c1c1c1c
  | 29 => 0x1e1e1e1e
  | 30 => 0x22222222
  | 31 => 0x1f1f1f1f
  | 32 => 0x20202020
  | 33 => 0x21212121
  | 34 => 0x1d1d1d1d
  | 35 => 0x23232323
  | 36 => 0x24242424
  | 37 => 0x29292929
  | 38 => 0x26252525
  | 39 => 0x25292929
  | 40 => 0x26262626
  | 41 => 0x29242424
  | 42 => 0x26262626
  | 43 => 0x25252525
  | 44 => 0x24292929
  | 45 => 0x282a2a2a
  | 46 => 0x27272727
  | 47 => 0x2a282828
  | 48 => 0x2a282828
  | 49 => 0x282b2b2b
  | 50 => 0x2b272727
  | 51 => 0x25262626
  | 52 => 0x29252525
  | 53 => 0x24242424
  | 54 => 0x282a2a2a
  | 55 => 0x2b2b2b2b
  | 56 => 0x272a2a2a
  | 57 => 0x272b2b2b
  | 58 => 0x2b282828
  | 59 => 0x2a272727
  | _ => 0
def B : Batch := ⟨4, BStart,
  0x08080309, [
  0x090b0a0c,
  0x03060407,
  0x07070e02,
  0x04030f05,
  0x0f0c0807,
  0x020b0f0b,
  0x0c0e0304,
  0x0e0d0c0e,
  0x0b000f04,
  0x0f02080e,
  0x02040a0d,
  0x0b0b040f,
  0x060c0f0c,
  0x0d0e0b0e,
  0x0f080d0d,
  0x0403030c,
  0x0b040703,
  0x06070b02,
  0x070a0907,
  0x0e0c0e0c,
  0x08030707,
  0x0509040b,
  0x0bff0708]⟩
theorem BChecked : good B = true := by decide +kernel
theorem budget : B.words.length ≤ 23 := by decide +kernel
theorem state0 : lane B.start 0 = readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070503010600030502060507020400060402070103000401 := by
  funext p
  have h : ∀ q : Site, lane B.start 0 q = readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070503010600030502060507020400060402070103000401 q := by decide +kernel
  exact h p
theorem covered0 : within (readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070503010600030502060507020400060402070103000401) 23 := by
  rw [← state0]
  exact weaken (replayBound B (by
    have h := BChecked
    simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
    exact h.2) ⟨0,by decide⟩) budget
theorem state1 : lane B.start 1 = readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070104020605070205030107010300040600030504000602 := by
  funext p
  have h : ∀ q : Site, lane B.start 1 q = readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070104020605070205030107010300040600030504000602 q := by decide +kernel
  exact h p
theorem covered1 : within (readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918070104020605070205030107010300040600030504000602) 23 := by
  rw [← state1]
  exact weaken (replayBound B (by
    have h := BChecked
    simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
    exact h.2) ⟨1,by decide⟩) budget
theorem state2 : lane B.start 2 = readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918030107050602040001040207000401030305060006050702 := by
  funext p
  have h : ∀ q : Site, lane B.start 2 q = readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918030107050602040001040207000401030305060006050702 q := by decide +kernel
  exact h p
theorem covered2 : within (readSite 0x27282b2a2b2a242526272b2828272a292526242629252924231d21201f221e1c1b1a1918030107050602040001040207000401030305060006050702) 23 := by
  rw [← state2]
  exact weaken (replayBound B (by
    have h := BChecked
    simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
    exact h.2) ⟨2,by decide⟩) budget
theorem state3 : lane B.start 3 = readSite 0x2a2b27272b282429252b282a2a2728242526292625262924231d21201f221e1c1b1a1918060003050300040102060507020701040705030106020400 := by
  funext p
  have h : ∀ q : Site, lane B.start 3 q = readSite 0x2a2b27272b282429252b282a2a2728242526292625262924231d21201f221e1c1b1a1918060003050300040102060507020701040705030106020400 q := by decide +kernel
  exact h p
theorem covered3 : within (readSite 0x2a2b27272b282429252b282a2a2728242526292625262924231d21201f221e1c1b1a1918060003050300040102060507020701040705030106020400) 23 := by
  rw [← state3]
  exact weaken (replayBound B (by
    have h := BChecked
    simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
    exact h.2) ⟨3,by decide⟩) budget
#print axioms covered0
end Fto.Construct23.PackedPilot
