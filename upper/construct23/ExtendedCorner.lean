import ExtendedCornerData
import WeakestMixedCorner

/-! The 24 frozen example endpoints and five long-middle endpoints, with a shared priced corner bank. -/
namespace Fto.Construct23.ExtendedCorner
open Fto Fto.Fibre Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion
open Fto.Construct23.MixedCornerWords Fto.Construct23.WeakestMixedCorner
open Fto.Construct23.MixedCornerBank

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def base (i : Fin 29) : State :=
  run (frame (row i).1.1) (back (row i).1.2)

def observed (i : Fin 29) : State := packedSite (row i).2.1

theorem base_observed : ∀ i, base i = observed i := by
  have h : ∀ (i : Fin 29) (j : Site), base i j = observed i j := by
    decide +kernel
  intro i
  funext j
  exact h i j

theorem base_legal (i : Fin 29) : legal (base i) :=
  legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal
    (frame_goal (row i).1.1)) _

theorem base_within (i : Fin 29) : within (base i) (row i).1.2.length := by
  refine ⟨back (back (row i).1.2), ?_, ?_⟩
  · simp only [back_length, Nat.le_refl]
  · unfold base
    rw [undo]
    exact frame_goal _

def bodySig (s : State) : Nat :=
  ((List.finRange 36).map fun i => s (Fin.ofNat 60 (24+i.val))).foldl
    (fun a b => 64*a+b) 0

theorem bodySig_eq {s t : State} (h : sameBase s t) : bodySig s = bodySig t := by
  have e : (fun i : Fin 36 => s (Fin.ofNat 60 (24+i.val))) =
      (fun i : Fin 36 => t (Fin.ofNat 60 (24+i.val))) := by
    funext i
    apply h
    simp only [Fin.val_ofNat]
    omega
  unfold bodySig
  rw [e]

theorem signature_link (i : Fin 29) : bodySig (base i) = (row i).2.2 := by
  rw [base_observed]
  have h : ∀ j : Fin 29, bodySig (observed j) = (row j).2.2 := by decide +kernel
  exact h i

theorem base_separate (i j : Fin 29) (h : sameBase (base i) (base j)) : i = j := by
  have distinct : ∀ a b : Fin 29, (row a).2.2 = (row b).2.2 → a = b := by
    decide +kernel
  apply distinct
  exact (signature_link i).symm.trans ((bodySig_eq h).trans (signature_link j))

private theorem nodup_of_mapped {α β : Type} (f : α → β) (xs : List α)
    (h : (xs.map f).Nodup) : xs.Nodup := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    apply List.nodup_cons.mpr
    refine ⟨?_, ih (List.nodup_cons.mp h).2⟩
    intro ha
    exact (List.nodup_cons.mp h).1 (List.mem_map.mpr ⟨a,ha,rfl⟩)

private theorem indices_nodup : (entries.attach : List Index).Nodup := by
  apply nodup_of_mapped Subtype.val
  have e : entries.attach.map Subtype.val = entries := by
    simpa using (List.attach_map_val (l := entries) (f := id))
  rw [e]
  exact nodup_of_mapped Prod.snd entries (rising_nodup _ sorted_signatures)

def selected (i : Fin 29) : List Index := entries.attach.filter
  (fun e => (word e).length + (row i).1.2.length ≤ 23)

def localPairs (i : Fin 29) : List (Fin 29 × Index) :=
  (selected i).map (fun e => (i,e))

def pairs : List (Fin 29 × Index) := (List.finRange 29).flatMap localPairs

theorem local_nodup (i : Fin 29) : (localPairs i).Nodup := by
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_map.mpr
  have h := (List.filter_sublist (p := fun e : Index =>
    (word e).length + (row i).1.2.length ≤ 23)).nodup indices_nodup
  exact (List.nodup_iff_pairwise_ne.mp h).imp
    (fun ne eq => ne (congrArg Prod.snd eq))

theorem pairs_nodup : pairs.Nodup := by
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_flatMap.mpr
  refine ⟨fun i _ => List.nodup_iff_pairwise_ne.mp (local_nodup i), ?_⟩
  apply (List.nodup_iff_pairwise_ne.mp (List.nodup_finRange 29)).imp
  intro i j ne x hx y hy eq
  obtain ⟨a,_,ha⟩ := List.mem_map.mp hx
  obtain ⟨b,_,hb⟩ := List.mem_map.mp hy
  apply ne
  exact (congrArg Prod.fst ha).trans ((congrArg Prod.fst eq).trans (congrArg Prod.fst hb).symm)

theorem pairs_length : pairs.length = 8215 := by
  -- Only word lengths are evaluated here. The physical bank was checked once.
  decide +kernel

theorem family :
    ((pairs.map (fun z => run (base z.1) (word z.2))).Nodup ∧
      (pairs.map (fun z => run (base z.1) (word z.2))).length = 8215) ∧
      ∀ s ∈ pairs.map (fun z => run (base z.1) (word z.2)), legal s ∧ within s 23 := by
  have cost : ∀ z ∈ pairs, (word z.2).length + (row z.1).1.2.length ≤ 23 := by
    intro z hz
    obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp hz
    obtain ⟨e,he,heq⟩ := List.mem_map.mp hi
    have h := (List.mem_filter.mp he).2
    have hh : (word e).length + (row i).1.2.length ≤ 23 := of_decide_eq_true h
    exact heq ▸ hh
  have h := MixedCornerBank.family base base_legal base_separate word word_fixed word_separate
    (fun i => (row i).1.2.length) base_within pairs pairs_nodup 23 cost
  exact ⟨⟨h.1.1,h.1.2.trans pairs_length⟩,h.2⟩

#print axioms family
#print axioms base_observed
end Fto.Construct23.ExtendedCorner
