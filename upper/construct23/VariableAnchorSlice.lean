import MultiTritSliceCapacity

/-! Whole-slice criterion for genuinely variable, priced corner families.
    The supply hypothesis must be established for every canonical base. -/
namespace Fto.Construct23.VariableAnchorSlice
open Fto Fto.Fibre Fto.Lower.LegalCoordinates
open Fto.Construct23.Guard221Symmetry Fto.Construct23.NamedSlicePortfolio
open Fto.Construct23.WholeSliceCornerBank Fto.Construct23.ArrivalUnion

private theorem after_cost {s : State} {n : Nat} (h : within s n)
    (w : List Move) : within (run s w) (n + w.length) := by
  obtain ⟨v,hv,hg⟩ := h
  refine ⟨back w ++ v, ?_, ?_⟩
  · rw [List.length_append, back_length]
    omega
  · rw [run_append, undo]
    exact hg

variable {A : Type} (point : A → Shell.Index → State) (price : A → Nat)

noncomputable def arrival (a : A) (w : List Move) (g : Symmetry.Index)
    (c : Shell.Index) : State := Symmetry.act g (run (point a c) w)

theorem arrival_spec (hl : ∀ a c, legal (point a c))
    (hw : ∀ a c, within (point a c) (price a))
    (a : A) (w : List Move) (g : Symmetry.Index)
    (c : Shell.Index) : legal (arrival point a w g c) ∧
      within (arrival point a w g c) (price a + w.length) := by
  have h := legal_run (hl a c) w
  exact ⟨(Fto.Construct23.SymmetryLegalTransfer.paired_transfer h g
      (price a + w.length)).1,
    paired_within h g (after_cost (hw a c) w)⟩

theorem arrival_inj (hl : ∀ a c, legal (point a c))
    (hi : ∀ a, Function.Injective (point a))
    (a : A) (w : List Move) (g : Symmetry.Index) :
    Function.Injective (arrival point a w g) := by
  intro c d he
  apply hi a
  have hh := congrArg (Symmetry.act
    (Fto.Construct23.SymmetryInverse.inverseIndex g)) he
  change Symmetry.act _ (Symmetry.act g (run (point a c) w)) =
    Symmetry.act _ (Symmetry.act g (run (point a d) w)) at hh
  rw [Fto.Construct23.SymmetryInverse.undo_action _ _
      (Symmetry.legal_labels (legal_run (hl a c) w)),
    Fto.Construct23.SymmetryInverse.undo_action _ _
      (Symmetry.legal_labels (legal_run (hl a d) w))] at hh
  have he' := congrArg (fun s => run s (back w)) hh
  simpa only [undo] using he'

/-- A variable anchor may carry free mixed pieces. Every base needs a
    charged arrival whose full corner family has that physical base.
    The criterion itself supplies no search or universal coverage. -/
theorem whole_slice (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (k : Nat)
    (hl : ∀ a c, legal (point a c))
    (hw : ∀ a c, within (point a c) (price a))
    (hi : ∀ a, Function.Injective (point a))
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (a : A) (w : List Move) (g : Symmetry.Index),
        price a + w.length ≤ k ∧
        ∀ c, sameBase (arrival point a w g c) (bodyAt (fiber p t q) e)) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  apply whole_slice_from_arrivals ht k
  intro q e
  obtain ⟨a,w,g,hcost,hbase⟩ := supply q e
  refine ⟨arrival point a w g, fun _ => [], fun _ => k,
    fun c => (arrival_spec point price hl hw a w g c).1,
    fun c => weaken (arrival_spec point price hl hw a w g c).2 hcost,
    hbase, ?_, ?_⟩
  · intro c d hc
    apply arrival_inj point hl hi a w g
    funext j
    by_cases hj : j.val < 24
    · exact hc j hj
    · exact (hbase c j (by omega)).trans (hbase d j (by omega)).symm
  · intro c
    simp

#print axioms arrival_spec
#print axioms arrival_inj
#print axioms whole_slice
end Fto.Construct23.VariableAnchorSlice
