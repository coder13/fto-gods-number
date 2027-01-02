import Fto.Lower.StripeSchedule
namespace Fto.Lower.BlockRelabel
open LegalCoordinates LegalSymmetrySchedule BlockLadder GlobalCheckerBBridge
open PinnedSymmetry (change)
open Algebra (Shift)
open RegionMass (Sound)
set_option maxHeartbeats 2000000

def indices : List (Fin 48) := [0,1,2,3,5,6,7,9,10,12,16,18,19,24,25,26,27,28,34,37,38,39,42,45]

def carries (c : Fin 48) (m : Shift) (n : Move) :=
  ∀ i, src n (Symmetry.pos (0,c) i) = Symmetry.pos (0,c) (src (bMove m) i)
instance (c m n) : Decidable (carries c m n) := by unfold carries; infer_instance

theorem side : ∀ c : Fin 48, (∀ m, ∃ n : Shift,
    carries c m (if c ∈ indices then bMove n else Algebra.move n)) := by decide +kernel

theorem excludes : ∀ c : Fin 48, c ∉ indices → ∀ n : Shift, ¬ carries c 0 (bMove n) :=
  by decide +kernel

theorem exactSide (c : Fin 48) :
    c ∈ indices ↔ ∀ m, ∃ n : Shift, carries c m (bMove n) := by
  constructor
  · intro h m
    simpa only [if_pos h] using side c m
  · intro all
    obtain ⟨n,h⟩ := all 0
    exact Classical.byContradiction (fun miss => excludes c miss n h)

theorem moveBack (c : Fin 48) (hc : c ∈ indices) (s : State) (w : List Shift) :
    ∃ v : List Shift, run (Symmetry.act (0,c) s) (w.map bMove) =
      Symmetry.act (0,c) (run s (v.map bMove)) := by
  induction w generalizing s with
  | nil => exact ⟨[],rfl⟩
  | cons m w ih =>
    obtain ⟨n,h⟩ := (exactSide c).mp hc m
    obtain ⟨v,g⟩ := ih (step s (bMove n))
    have e : step (Symmetry.act (0,c) s) (bMove m) =
        Symmetry.act (0,c) (step s (bMove n)) := by
      funext i
      exact congrArg (fun j => Symmetry.col (0,c) (s j)) (h i).symm
    refine ⟨n::v,?_⟩
    change run (step (Symmetry.act (0,c) s) (bMove m)) _ = _
    rw [e]
    exact g

theorem atMember {s t : Position} {k} (ok : Sound (region s) k)
    (h : Reach s.val t.val) : within t.val k := by
  obtain ⟨i,e,w⟩ := ok _ ⟨⟨t,h⟩,rfl⟩
  have q := rank_injective e
  rw [q] at w
  exact (NativeRotation.within_rotation _ t.val k).mp w

theorem shift {s : Position} {k} (ok : Sound (region s) k)
    (c : Fin 48) (hc : c ∈ indices) : Sound (region (change s c)) k := by
  apply transfer
  intro w
  obtain ⟨v,h⟩ := moveBack c hc s.val w
  change within (run (Symmetry.act (0,c) s.val) _) _
  rw [h]
  let t : Position := ⟨_,legal_run s.property (v.map bMove)⟩
  have rel : Related t (change t c) := ⟨(0,c),rfl⟩
  exact (within_transport rel).mp (atMember (t:=t) ok ⟨v,rfl⟩)

#print axioms exactSide
#print axioms shift
end Fto.Lower.BlockRelabel
