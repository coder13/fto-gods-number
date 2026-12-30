import Fto.RouteInput
import Fto.BitPhysical

/-! Optional concrete trial. The elaborator supplies an untrusted list of
natural numbers, the kernel checks their action without trusting the file.
From lean/ after generating ../data/upper/bitroute/c0m0.bin run
lake env lean Trials/EdgeRoute.lean. -/

namespace Fto.Physical.ProductGraph.BitDownhill.Trial
open Projection
set_option maxRecDepth 16384
set_option maxHeartbeats 500000000
set_option shiftLeft.threshold 10000000

def network : Network := readEdgeNetwork "../data/upper/bitroute/c0m0.bin"
-- Internal search move 0 is move 7 in the physical pullback numbering.
theorem destination : CentreGraph.dest (CentreGraph.code 0 7) = 135 := by decide +kernel
theorem valid : BitRoute.valid network = true := by decide +kernel
theorem live : BitRoute.route network (2^Width - 1) = 2^Width - 1 := by decide +kernel

theorem face0 : failed network 0 7 0 = 0 := by decide +kernel
theorem face1 : failed network 0 7 1 = 0 := by decide +kernel
theorem face2 : failed network 0 7 2 = 0 := by decide +kernel
theorem face3 : failed network 0 7 3 = 0 := by decide +kernel

theorem checked : Verified 0 7 network := by
  apply physical valid live
  intro f
  have h : f = 0 ∨ f = 1 ∨ f = 2 ∨ f = 3 :=
    (by decide +kernel : ∀ f : Face, f = 0 ∨ f = 1 ∨ f = 2 ∨ f = 3) f
  rcases h with rfl|rfl|rfl|rfl
  · exact face0
  · exact face1
  · exact face2
  · exact face3

theorem transition (d : Slot → Fin 11) (q : Slot) (hq : row q = 0) :
    ∃ j : E, (∀ x : Nat, (BitRoute.route network x).testBit (col q).val = x.testBit j.val) ∧
      canon (false,step ((concrete d).rep q) 7) = (concrete d).atSlot (pack 135 j) := by
  obtain ⟨j,hj,he⟩ := BitRoute.source_lt checked.valid checked.padding (col q).isLt
  let k : E := ⟨j,hj⟩
  refine ⟨k,he,?_⟩
  have h := edgeStep d q 7 k (checked.labels q hq k he)
  rwa [edgeNext,hq,destination] at h

#print axioms transition

end Fto.Physical.ProductGraph.BitDownhill.Trial
