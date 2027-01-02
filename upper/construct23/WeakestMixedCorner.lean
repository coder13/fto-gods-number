import MixedCornerWordsVerified

/-! One concrete endpoint of the weakest frozen single-anchor slice.
    This is a finite family, not coverage of that slice. -/
namespace Fto.Construct23.WeakestMixedCorner
open Fto Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion
open Fto.Construct23.MixedCornerWords Fto.Construct23.MixedCornerBank

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def answer : List Move := [6,8,11,8,13,9,2,15,1]
def base : State := run (frame 4) (back answer)

theorem base_legal : legal base :=
  legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal (frame_goal 4)) _

theorem base_within : within base 9 := by
  refine ⟨back (back answer), ?_, ?_⟩
  · simp [back_length, answer]
  · unfold base
    rw [undo]
    exact frame_goal 4

/-- Link the word-defined base to the exported 60-site state. -/
def observed : State := fun i =>
  ([1,3,5,7,5,3,0,6,6,0,4,2,4,0,3,1,2,7,5,6,1,7,2,4,30,35,31,26,34,29,27,33,24,25,32,28,41,36,38,37,36,37,37,41,38,39,40,43,39,42,40,36,38,41,43,39,42,43,42,40] : List Nat).getD i.val 0

theorem base_observed : base = observed := by
  funext i
  have h : ∀ j : Site, base j = observed j := by decide +kernel
  exact h i

private theorem nodup_of_mapped {α β : Type} (f : α → β) (xs : List α)
    (h : (xs.map f).Nodup) : xs.Nodup := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    apply List.nodup_cons.mpr
    refine ⟨?_, ih (List.nodup_cons.mp h).2⟩
    intro ha
    exact (List.nodup_cons.mp h).1 (List.mem_map.mpr ⟨a,ha,rfl⟩)

private theorem eq_of_signature (xs : List Entry) (hn : (xs.map Prod.snd).Nodup)
    {a b : Entry} (ha : a ∈ xs) (hb : b ∈ xs) (he : a.2 = b.2) : a = b := by
  induction xs with
  | nil => simp at ha
  | cons x xs ih =>
    have hh := List.nodup_cons.mp hn
    rcases List.mem_cons.mp ha with ha | ha
    · subst a
      rcases List.mem_cons.mp hb with hb | hb
      · exact hb.symm
      · exact False.elim (hh.1 (List.mem_map.mpr ⟨b,hb,he.symm⟩))
    · rcases List.mem_cons.mp hb with hb | hb
      · subst b
        exact False.elim (hh.1 (List.mem_map.mpr ⟨a,ha,he⟩))
      · exact ih hh.2 ha hb

abbrev Index := {e : Entry // e ∈ entries}
def word (i : Index) : List Move := i.val.1

theorem word_fixed (i : Index) : fixed (word i) := (all_valid _ i.property).1

theorem word_separate (i j : Index)
    (h : Fto.Fibre.sameCorners (run solved (word i)) (run solved (word j))) : i = j := by
  apply Subtype.ext
  apply eq_of_signature entries (rising_nodup _ sorted_signatures) i.property j.property
  have hi := (all_valid _ i.property).2
  have hj := (all_valid _ j.property).2
  exact hi.symm.trans ((same_signature h).trans hj)

def selected : List Index := entries.attach.filter (fun i => (word i).length ≤ 14)

theorem selected_nodup : selected.Nodup := by
  have ha : entries.attach.Nodup := by
    apply nodup_of_mapped Subtype.val
    have e : entries.attach.map Subtype.val = entries := by
      simpa using (List.attach_map_val (l := entries) (f := id))
    rw [e]
    exact nodup_of_mapped Prod.snd entries (rising_nodup _ sorted_signatures)
  exact (List.filter_sublist).nodup ha

def pairs : List (Unit × Index) := selected.map (fun i => ((), i))

theorem pairs_nodup : pairs.Nodup := by
  apply nodup_of_mapped Prod.snd
  simpa [pairs, List.map_map, Function.comp_def] using selected_nodup

theorem pairs_length : pairs.length = 894 := by
  have e : selected.map Subtype.val = entries.filter (fun e => e.1.length ≤ 14) := by
    have a : entries.attach.map Subtype.val = entries := by
      simpa using (List.attach_map_val (l := entries) (f := id))
    calc
      selected.map Subtype.val =
          (entries.attach.map Subtype.val).filter (fun e => e.1.length ≤ 14) := by
            rw [List.filter_map]
            rfl
      _ = _ := by rw [a]
  have h : (entries.filter (fun e => e.1.length ≤ 14)).length = 894 := by decide +kernel
  simpa only [pairs, List.length_map] using
    (show selected.length = 894 from (List.length_map Subtype.val).symm.trans
      ((congrArg List.length e).trans h))

theorem family :
    ((pairs.map (fun z => run base (word z.2))).Nodup ∧
      (pairs.map (fun z => run base (word z.2))).length = 894) ∧
      ∀ s ∈ pairs.map (fun z => run base (word z.2)), legal s ∧ within s 23 := by
  have cost : ∀ z ∈ pairs, (word z.2).length + 9 ≤ 23 := by
    intro z hz
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hz
    have h := (List.mem_filter.mp hi).2
    have hh : (word i).length ≤ 14 := of_decide_eq_true h
    change (word i).length + 9 ≤ 23
    omega
  have h := MixedCornerBank.family (fun _ : Unit => base) (fun _ => base_legal)
    (fun _ _ _ => Subsingleton.elim _ _) word word_fixed word_separate
    (fun _ => 9) (fun _ => base_within) pairs pairs_nodup 23 cost
  exact ⟨⟨h.1.1, h.1.2.trans pairs_length⟩,h.2⟩

#print axioms family
#print axioms base_observed
end Fto.Construct23.WeakestMixedCorner
