import Fto.RingTargets
import Fto.Representatives
import Fto.CornerKey

namespace Fto.Physical
open Projection Algebra Coverage

def ringState (k : RingId) := variantState (ringLabel k) (ringEdge k)
def allowance (k : RingId) (d : Edge) : Nat := if needs22 k d then 22 else 23

-- Every site read by the symmetry must be in the fixed part of the input.
def RingCheck (j : Label) := ∀ e, representative j e = e →
  let k := ringId j e
  let d := ringDiff j e
  let g := ringSym j e
  allowance k d ≤ 32 - budget j ∧
  ∀ r f i, relevant (Symmetry.pos g (ringSite r f i)) ∧
    Symmetry.act g (variantState j e) (ringSite r f i) =
      ringState k (ringSite r f (i + offset d f))

set_option maxHeartbeats 40000000
set_option maxRecDepth 12000

private theorem ringRowProof0 : RingCheck 0 := by unfold RingCheck; decide +kernel
private theorem ringRowProof1 : RingCheck 1 := by unfold RingCheck; decide +kernel
private theorem ringRowProof2 : RingCheck 2 := by unfold RingCheck; decide +kernel
private theorem ringRowProof3 : RingCheck 3 := by unfold RingCheck; decide +kernel
private theorem ringRowProof4 : RingCheck 4 := by unfold RingCheck; decide +kernel
private theorem ringRowProof5 : RingCheck 5 := by unfold RingCheck; decide +kernel
private theorem ringRowProof6 : RingCheck 6 := by unfold RingCheck; decide +kernel
private theorem ringRowProof7 : RingCheck 7 := by unfold RingCheck; decide +kernel
private theorem ringRowProof8 : RingCheck 8 := by unfold RingCheck; decide +kernel
private theorem ringRowProof9 : RingCheck 9 := by unfold RingCheck; decide +kernel
private theorem ringRowProof10 : RingCheck 10 := by unfold RingCheck; decide +kernel
private theorem ringRowProof11 : RingCheck 11 := by unfold RingCheck; decide +kernel
private theorem ringRowProof12 : RingCheck 12 := by unfold RingCheck; decide +kernel
private theorem ringRowProof13 : RingCheck 13 := by unfold RingCheck; decide +kernel
private theorem ringRowProof14 : RingCheck 14 := by unfold RingCheck; decide +kernel
private theorem ringRowProof15 : RingCheck 15 := by unfold RingCheck; decide +kernel
private theorem ringRowProof16 : RingCheck 16 := by unfold RingCheck; decide +kernel
private theorem ringRowProof17 : RingCheck 17 := by unfold RingCheck; decide +kernel
private theorem ringRowProof18 : RingCheck 18 := by unfold RingCheck; decide +kernel
private theorem ringRowProof19 : RingCheck 19 := by unfold RingCheck; decide +kernel
private theorem ringRowProof20 : RingCheck 20 := by unfold RingCheck; decide +kernel
private theorem ringRowProof21 : RingCheck 21 := by unfold RingCheck; decide +kernel
private theorem ringRowProof22 : RingCheck 22 := by unfold RingCheck; decide +kernel
private theorem ringRowProof23 : RingCheck 23 := by unfold RingCheck; decide +kernel
private theorem ringRowProof24 : RingCheck 24 := by unfold RingCheck; decide +kernel
private theorem ringRowProof25 : RingCheck 25 := by unfold RingCheck; decide +kernel
private theorem ringRowProof26 : RingCheck 26 := by unfold RingCheck; decide +kernel

theorem normalized : ∀ j, RingCheck j := by
  intro j
  have cases : ∀ j : Label, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 ∨ j = 5 ∨ j = 6 ∨ j = 7 ∨ j = 8 ∨ j = 9 ∨ j = 10 ∨ j = 11 ∨ j = 12 ∨ j = 13 ∨ j = 14 ∨ j = 15 ∨ j = 16 ∨ j = 17 ∨ j = 18 ∨ j = 19 ∨ j = 20 ∨ j = 21 ∨ j = 22 ∨ j = 23 ∨ j = 24 ∨ j = 25 ∨ j = 26 := by decide +kernel
  rcases cases j with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · exact ringRowProof0
  · exact ringRowProof1
  · exact ringRowProof2
  · exact ringRowProof3
  · exact ringRowProof4
  · exact ringRowProof5
  · exact ringRowProof6
  · exact ringRowProof7
  · exact ringRowProof8
  · exact ringRowProof9
  · exact ringRowProof10
  · exact ringRowProof11
  · exact ringRowProof12
  · exact ringRowProof13
  · exact ringRowProof14
  · exact ringRowProof15
  · exact ringRowProof16
  · exact ringRowProof17
  · exact ringRowProof18
  · exact ringRowProof19
  · exact ringRowProof20
  · exact ringRowProof21
  · exact ringRowProof22
  · exact ringRowProof23
  · exact ringRowProof24
  · exact ringRowProof25
  · exact ringRowProof26

def shortOffsets := ((List.finRange 27).map fun k =>
  ((List.finRange 81).filter (needs22 k)).length).sum

theorem offsets : shortOffsets = 531 := by decide +kernel

/-- A base has solved corners and fixed ring sites. Only the opposite
    centres can vary. One collection of anchors may be shared over all
    prescribed shifts of the same base. -/
def baseKey (k : RingId) (s : State) :=
  framed s ∧ Fibre.sameCorners s solved ∧ ∀ r f i, s (ringSite r f i) = ringState k (ringSite r f i)

def Covers (k : RingId) (s : State) := ∀ a : Block, a.length ≤ 11 →
  within (run s (turns a)) (allowance k (eWord a))

def RingFinishes := ∀ k s, baseKey k s → Covers k s

theorem ringReduce (f : RingFinishes) : Representatives := by
  rintro j e he t ⟨s,hs,ho⟩ ht
  have small := (OneSide.normalizeFor (fun _ => False) hs (fun ⟨_,h⟩ => h) ho).1
  have moved := compose ho (Symmetry.generated small (ringSym j e))
  have h := normalized j e he
  have shift : shiftedRings (ringState (ringId j e)) (Symmetry.act (ringSym j e) t)
      (ringDiff j e) := by
    intro r g i
    obtain ⟨hp,hq⟩ := h.2 r g i
    rw [← hq]
    exact congrArg _ ((template_iff ..).mp ht _ hp).symm
  obtain ⟨b,hb,hc,hr,a,hl,hd,ha⟩ := strip (toFrame ⟨s,hs,moved⟩) shift
  have bound := f (ringId j e) b ⟨hb,hc,hr⟩ a hl
  rw [hd,ha] at bound
  have sol := RawOrbit.undo hs moved (weaken bound h.1)
  exact Orbit.expand (P := (· = s)) (fun _ eq => eq.symm ▸ sol) t ho

theorem ring32 (h : Entrances) (f : RingFinishes) : upper 32 :=
  representative32 h (ringReduce f)

end Fto.Physical
