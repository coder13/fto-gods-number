import ElevenBlocks
import Fto.Lower.LegalCoordinates
import SymmetryLegalTransfer

/-! Physical coverage of a B orbit after a charged entrance. -/
namespace Fto.Construct23.GuardCoreOrbit
open Fto Fto.Construct23.CheckerSideSwap Fto.Construct23.ElevenBlocks
open Fto.Construct23.ArrivalUnion

/-- A single entrance prices every B continuation at the certified
    diameter, independently of the chosen representative word. -/
theorem covered (r : Fin 12) (head tail : List Move)
    (ht : ∀ m ∈ tail, onB m) (hc : head.length + 11 ≤ 16) :
    legal (run (run (frame r) head) tail) ∧
      within (run (run (frame r) head) tail) 16 := by
  obtain ⟨v, _, hv, he⟩ := eleven_native tail ht
  have eq : run (frame r) (head ++ v) = run (run (frame r) head) tail := by
    rw [run_append, he _ (bounded_run _ (frame_bounded r) head)]
  refine ⟨legal_run (legal_run ?_ head) tail, back (head ++ v), ?_, ?_⟩
  · exact Fto.Construct23.SymmetryLegalTransfer.goal_legal (frame_goal r)
  · rw [back_length, List.length_append]
    omega
  · rw [← eq, undo]
    exact frame_goal r

/-- General budget for the same orbit construction, including six move
    entrances. The diameter is charged once for the whole B continuation. -/
theorem covered_at (r : Fin 12) (head tail : List Move) (k : Nat)
    (ht : ∀ m ∈ tail, onB m) (hc : head.length + 11 ≤ k) :
    within (run (run (frame r) head) tail) k := by
  obtain ⟨v, _, hv, he⟩ := eleven_native tail ht
  have eq : run (frame r) (head ++ v) = run (run (frame r) head) tail := by
    rw [run_append, he _ (bounded_run _ (frame_bounded r) head)]
  refine ⟨back (head ++ v), ?_, ?_⟩
  · rw [back_length, List.length_append]
    omega
  · rw [← eq, undo]
    exact frame_goal r

/-- A priced shell entry supplies an actual B word for the requested
    coordinates. A physical target with those coordinates inherits its bound. -/
theorem coordinate_covered (r : Fin 12) (head w : List Move)
    (u : List Fto.Algebra.Shift) (c : Fto.Shell.Index) (e : Fto.Algebra.Edge)
    (d k : Nat) (hd : d < 12)
    (hit : (Fto.Shell.reach c).testBit (Fto.Shell.addr d e) = true)
    (hc : Fto.Algebra.cWord u = Fto.Shell.perm c)
    (he : Fto.Algebra.eWord u = e)
    (target : run (run (frame r) head) (u.map bmove) =
      run (run (frame r) head) w)
    (cost : head.length + d ≤ k) :
    within (run (run (frame r) head) w) k := by
  obtain ⟨v, hv, hvc, hve⟩ := priced d hd c e hit
  have eq := same_run (hvc.trans hc.symm) (hve.trans he.symm)
    (run (frame r) head) (bounded_run _ (frame_bounded r) head)
  refine ⟨back (head ++ v.map bmove), ?_, ?_⟩
  · rw [back_length, List.length_append, List.length_map]
    omega
  · have full : run (frame r) (head ++ v.map bmove) =
        run (run (frame r) head) w := by rw [run_append, eq, target]
    rw [← full, undo]
    exact frame_goal r

/-- Distinctness is a separate physical premise. It can be established by
    injectivity of the corner projection on the chosen core actions. -/
theorem distinct_images {α : Type} (xs : List α) (f : α → State)
    (hd : xs.Nodup) (hi : Function.Injective f) : (xs.map f).Nodup :=
  by
    apply List.pairwise_map.mpr
    exact hd.imp (fun hab eq => hab (hi eq))

/-- Distinct corner restrictions suffice even when the remaining sites
    repeat colors. The hypothesis concerns the actual physical images. -/
theorem corner_images_injective {α : Type} (f : α → State)
    (h : Function.Injective (fun a => fun i : Fin 24 =>
      f a (Fin.ofNat 60 i.val))) : Function.Injective f := by
  intro a b e
  apply h
  exact congrArg (fun s : State => fun i : Fin 24 => s (Fin.ofNat 60 i.val)) e

/-- Count a physical orbit using a finite index with distinct corner
    restrictions. The length is the number of states in this image. -/
theorem orbit_count (f : Fin 11520 → State)
    (h : Function.Injective (fun a => fun i : Fin 24 =>
      f a (Fin.ofNat 60 i.val))) :
    ((List.finRange 11520).map f).Nodup ∧
      ((List.finRange 11520).map f).length = 11520 := by
  exact ⟨distinct_images _ _ (List.nodup_finRange _) (corner_images_injective f h),
    by simp⟩

/-- A full orbit can be counted using the physical corner catalogue.
    Each indexed state must have the indicated corner rank and be reached
    from the same entrance using B moves. -/
theorem indexed_orbit (r : Fin 12) (head : List Move) (k : Nat)
    (f : Fin 11520 → State) (hf : ∀ i, legal (f i))
    (rank : ∀ i, Fto.Lower.LegalCoordinates.cornerRank (f i) (hf i) = i)
    (arrival : ∀ i, ∃ w : List Move, (∀ m ∈ w, onB m) ∧
      run (run (frame r) head) w = f i)
    (cost : head.length + 11 ≤ k) :
    ((List.finRange 11520).map f).Nodup ∧
      ((List.finRange 11520).map f).length = 11520 ∧
      ∀ s ∈ (List.finRange 11520).map f, legal s ∧ within s k := by
  have inj : Function.Injective f := by
    intro i j eq
    have e : (⟨f i, hf i⟩ : Fto.Lower.LegalCoordinates.Position) = ⟨f j, hf j⟩ :=
      Subtype.ext eq
    have h := congrArg (fun s : Fto.Lower.LegalCoordinates.Position =>
      Fto.Lower.LegalCoordinates.cornerRank s.val s.property) e
    simpa only [rank] using h
  refine ⟨distinct_images _ _ (List.nodup_finRange _) inj, by simp, ?_⟩
  intro s hs
  obtain ⟨i, _, rfl⟩ := List.mem_map.mp hs
  obtain ⟨w, hw, he⟩ := arrival i
  exact ⟨hf i, he ▸ covered_at r head w k hw cost⟩

#print axioms covered
#print axioms distinct_images
end Fto.Construct23.GuardCoreOrbit
