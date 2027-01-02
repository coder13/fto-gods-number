import ArrivalUnion

/-! Transfer a costed head/tail certificate through a parameterized state
    map. The map need only commute with the terminal move alphabet. -/
namespace Fto.Construct23.EquivariantTransfer
open Fto Fto.Construct23.ArrivalUnion

theorem run_commute (F : State → State) (allowed : Move → Prop)
    (comm : ∀ s m, allowed m → F (step s m) = step (F s) m)
    (w : List Move) (hw : ∀ m ∈ w, allowed m) (s : State) :
    F (run s w) = run (F s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change F (run (step s m) w) = run (step (F s) m) w
    rw [ih (fun k hk => hw k (List.mem_cons_of_mem _ hk)), comm s m (hw m (by simp))]

/-- The new head must actually reach the transported endpoint. Its own
    length is charged, so the statement also permits a parameterized head. -/
theorem transfer (F : State → State) (allowed : Move → Prop)
    (comm : ∀ s m, allowed m → F (step s m) = step (F s) m)
    (oldStart newStart : State) (oldHead newHead tailWord : List Move)
    (hs : goal newStart) (ht : ∀ m ∈ tailWord, allowed m)
    (anchor : run newStart newHead = F (run oldStart oldHead))
    (cost : newHead.length + tailWord.length ≤ 23) :
    within (F (run (run oldStart oldHead) tailWord)) 23 := by
  have eq : run newStart (newHead ++ tailWord) =
      F (run (run oldStart oldHead) tailWord) := by
    rw [run_append, anchor, run_commute F allowed comm tailWord ht]
  refine ⟨back (newHead ++ tailWord), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using cost
  · rw [← eq, undo]
    exact hs

/-- Relabeling can depend on the H-site orbit, represented by `key`.
    Equal original labels in the same key must have equal new labels. -/
def relabel {K : Type} (key : Site → K) (f : K → Nat → Nat) (s : State) : State :=
  fun i => f (key i) (s i)

theorem relabel_commute {K : Type} (key : Site → K) (f : K → Nat → Nat)
    {m : Move} (stableKey : ∀ i, key (src m i) = key i) (s : State) :
    relabel key f (step s m) = step (relabel key f s) m := by
  funext i
  exact (congrArg (fun k => f k (s (src m i))) (stableKey i)).symm

def compatible {K : Type} (key : Site → K) (s t : State) : Prop :=
  ∀ i j, key i = key j → s i = s j → t i = t j

/-- Exact test for whether a site-keyed label map can align two anchors.
    Repeated labels are handled by the compatibility condition. -/
theorem compatible_iff {K : Type} (key : Site → K) (s t : State) :
    compatible key s t ↔ ∃ f : K → Nat → Nat, relabel key f s = t := by
  classical
  constructor
  · intro h
    let f : K → Nat → Nat := fun k v =>
      if e : ∃ i, key i = k ∧ s i = v then t (Classical.choose e) else 0
    refine ⟨f, ?_⟩
    funext i
    have e : ∃ j, key j = key i ∧ s j = s i := ⟨i,rfl,rfl⟩
    change f (key i) (s i) = t i
    dsimp only [f]
    simp only [dif_pos e]
    exact h _ i (Classical.choose_spec e).1 (Classical.choose_spec e).2
  · rintro ⟨f,hf⟩ i j hk hv
    rw [← hf]
    exact (congrArg (fun k => f k (s i)) hk).trans (congrArg (f (key j)) hv)

/-- Compatibility tests the anchor alignment. Commutation for all allowed
    moves and a costed new prefix remain independent obligations. -/
theorem relabel_transfer {K : Type} (key : Site → K) (f : K → Nat → Nat)
    (allowed : Move → Prop)
    (stableKey : ∀ m, allowed m → ∀ i, key (src m i) = key i)
    (oldStart newStart : State) (oldHead newHead tailWord : List Move)
    (hs : goal newStart) (ht : ∀ m ∈ tailWord, allowed m)
    (anchor : run newStart newHead = relabel key f (run oldStart oldHead))
    (cost : newHead.length + tailWord.length ≤ 23) :
    within (relabel key f (run (run oldStart oldHead) tailWord)) 23 :=
  transfer (relabel key f) allowed
    (fun s m hm => relabel_commute key f (stableKey m hm) s)
    oldStart newStart oldHead newHead tailWord hs ht anchor cost

/-- A legal one-turn target already obstructs indiscriminate relabeling.
    Sites 36 and 37 start with the same centre colour and diverge. -/
theorem repeated_control {K : Type} (key : Site → K)
    (same : key 36 = key 37) :
    ¬ ∃ f : K → Nat → Nat, relabel key f solved = step solved 3 := by
  rintro ⟨f,hf⟩
  have hc := (compatible_iff key solved (step solved 3)).2 ⟨f,hf⟩
  have he : solved (36 : Site) = solved 37 := by decide +kernel
  have hn : step solved 3 (36 : Site) ≠ step solved 3 37 := by decide +kernel
  exact hn (hc 36 37 same he)

theorem no_checkerboard_relabel {K : Type} (key : Site → K)
    (stableKey : ∀ m : Move, m.val ∈ ([3,4,6,7,11,12,14,15] : List Nat) →
      ∀ i, key (src m i) = key i) :
    ¬ ∃ f : K → Nat → Nat, relabel key f solved = step solved 3 := by
  have h₁ := stableKey 4 (by decide) 36
  have h₂ := stableKey 11 (by decide) 37
  have e : src 4 (36 : Site) = src 11 37 := by decide +kernel
  exact repeated_control key (h₁.symm.trans ((congrArg key e).trans h₂))

#print axioms run_commute
#print axioms transfer
#print axioms compatible_iff
#print axioms relabel_transfer
#print axioms no_checkerboard_relabel
end Fto.Construct23.EquivariantTransfer
