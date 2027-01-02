import MultiTritSliceCriterion

/-! Price arbitrary physical exits from the all-trit families.
    Distinctness can be checked on twelve edge readings. -/
namespace Fto.Construct23.MultiTritPriced
open Fto Fto.Construct23.MultiTritSymmetry
open Fto.Construct23.MultiTritSliceCriterion
open Fto.Construct23.MultiTritSuffix Fto.Construct23.ArrivalUnion

def price : Family → Nat
  | .inl i => 16 + (item i).2.length
  | .inr i => 16 + (Fto.Construct23.MixedSliceTranslations.suffix i).length

theorem family_priced (i : Family) (c : Shell.Index) :
    within (family i c) (price i) := by
  cases i with
  | inl i =>
    change within (run (FullBPhysical.point (c,Algebra.eWord (item i).1)) (item i).2)
      (16 + (item i).2.length)
    rw [Nat.add_comm 16]
    exact (priced (item i).1 (item i).2 c).2
  | inr i => exact (Fto.Construct23.MixedSliceTranslations.point_priced (i,c)).2.2

theorem placed_priced (g : Symmetry.Index) (i : Family) (c : Shell.Index) :
    within (placed g i c) (price i) :=
  Fto.Construct23.WholeSliceCornerBank.paired_within
    (family_spec i c).1 g (family_priced i c)

private theorem edge_src : ∀ (m : Move) (j : Fin 12),
    24 ≤ (src m (edgeSite j)).val ∧ (src m (edgeSite j)).val < 36 := by
  decide +kernel

def moveEdge (m : Move) (e : Fin 12 → Nat) (j : Fin 12) : Nat :=
  e ⟨(src m (edgeSite j)).val - 24, by have := edge_src m j; omega⟩

theorem edge_step (s : State) (m : Move) :
    edgeRead (step s m) = moveEdge m (edgeRead s) := by
  funext j
  change s (src m (edgeSite j)) =
    s (edgeSite ⟨(src m (edgeSite j)).val - 24, _⟩)
  congr 1
  apply Fin.ext
  change (src m (edgeSite j)).val =
    (24 + ((src m (edgeSite j)).val - 24)) % 60
  have := edge_src m j
  omega

def afterEdges (w : List Move) (e : Fin 12 → Nat) := w.foldl (fun a m => moveEdge m a) e

theorem edge_run (s : State) (w : List Move) :
    edgeRead (run s w) = afterEdges w (edgeRead s) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change edgeRead (run (step s m) w) = afterEdges w (moveEdge m (edgeRead s))
    rw [ih, edge_step]

private theorem extend_within {s : State} {n : Nat} (h : within s n)
    (w : List Move) : within (run s w) (n + w.length) := by
  obtain ⟨v,hv,hg⟩ := h
  refine ⟨back w ++ v, ?_, ?_⟩
  · rw [List.length_append, back_length]
    omega
  · rw [run_append, ArrivalUnion.undo]
    exact hg

noncomputable def endpoint {T : Type} (pick : T → Symmetry.Index × Family)
    (exit : T → List Move) (z : T × Shell.Index) : State :=
  run (placed (pick z.1).1 (pick z.1).2 z.2) (exit z.1)

theorem endpoint_spec {T : Type} (pick : T → Symmetry.Index × Family)
    (exit : T → List Move) (z : T × Shell.Index) :
    legal (endpoint pick exit z) ∧
      within (endpoint pick exit z) (price (pick z.1).2 + (exit z.1).length) :=
  ⟨legal_run (placed_spec _ _ _).1 _,
    extend_within (placed_priced _ _ _) _⟩

theorem endpoint_injective {T : Type} (pick : T → Symmetry.Index × Family)
    (exit : T → List Move)
    (sep : Function.Injective (fun x =>
      afterEdges (exit x) (edgeImage (pick x).1 (signature (pick x).2)))) :
    Function.Injective (endpoint pick exit) := by
  rintro ⟨x,c⟩ ⟨y,d⟩ he
  have hxy : x = y := by
    apply sep
    have h := congrArg edgeRead he
    simpa only [endpoint, placed, edge_run, edge_image, signature_link] using h
  subst y
  apply Prod.ext
  · rfl
  · apply placed_injective (pick x).1 (pick x).2
    have h := congrArg (fun s => run s (back (exit x))) he
    change run (run (placed _ _ c) (exit x)) (back (exit x)) =
      run (run (placed _ _ d) (exit x)) (back (exit x)) at h
    simpa only [ArrivalUnion.undo] using h

#print axioms family_priced
#print axioms endpoint_spec
#print axioms endpoint_injective
end Fto.Construct23.MultiTritPriced
