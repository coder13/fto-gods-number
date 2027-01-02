import MultiTritSuffix
import WholeSliceCornerBank

/-! Free paired transport of the physically separated multi-trit families.
A distinct physical edge reading is sufficient to separate whole families. -/
namespace Fto.Construct23.MultiTritSymmetry
open Fto Fto.Construct23.MultiTritSuffix Fto.Construct23.WeakSliceFiber

abbrev Family := Fin 96 ⊕ Fin 81

noncomputable def family : Family → Shell.Index → State
  | .inl i, c => endpoint i c
  | .inr i, c => Fto.Construct23.MixedSliceTranslations.point (i,c)

private def embed : Family × Shell.Index →
    (Fin 96 × Shell.Index) ⊕ (Fin 81 × Shell.Index)
  | (.inl i,c) => .inl (i,c)
  | (.inr i,c) => .inr (i,c)

private theorem embed_inj : Function.Injective embed := by
  rintro ⟨i,c⟩ ⟨j,d⟩ h
  cases i <;> cases j <;> simp [embed] at h
  · exact Prod.ext (congrArg Sum.inl h.1) h.2
  · exact Prod.ext (congrArg Sum.inr h.1) h.2

theorem family_inj : Function.Injective
    (fun x : Family × Shell.Index => family x.1 x.2) := by
  have eq (x) : combined (embed x) = family x.1 x.2 := by
    rcases x with ⟨i,c⟩
    cases i <;> rfl
  intro x y h
  apply embed_inj
  apply combined_injective
  rw [eq, eq]
  exact h

theorem family_spec (i : Family) (c : Shell.Index) :
    legal (family i c) ∧ inSlice (family i c) ∧ within (family i c) 23 := by
  cases i with
  | inl i =>
    obtain ⟨hl,hs,hw⟩ := endpoint_spec i c
    exact ⟨hl,hs,weaken hw (by decide)⟩
  | inr i => exact Fto.Construct23.MixedSliceTranslations.point_bound (i,c)

theorem family_edge (i : Family) (c d : Shell.Index) :
    edgeRead (family i c) = edgeRead (family i d) := by
  cases i with
  | inl i => exact (edge_control i c).trans (edge_control i d).symm
  | inr i =>
    change edgeRead (Fto.Construct23.MixedSliceTranslations.point (i,c)) =
      edgeRead (Fto.Construct23.MixedSliceTranslations.point (i,d))
    rw [edges_agree, edges_agree]
    exact (Fto.Construct23.MixedSliceTranslations.edge_point i c).trans
      (Fto.Construct23.MixedSliceTranslations.edge_point i d).symm

def edgeIndex (g : Symmetry.Index) (j : Fin 12) : Fin 12 :=
  ⟨(Symmetry.pos g (edgeSite j)).val - 24, by
    have hb := Fto.Construct23.SliceSignature.pos_edge g j
    change 24 ≤ (Symmetry.pos g (edgeSite j)).val ∧
      (Symmetry.pos g (edgeSite j)).val < 36 at hb
    omega⟩

def edgeImage (g : Symmetry.Index) (e : Fin 12 → Nat) : Fin 12 → Nat :=
  fun j => Symmetry.col g (e (edgeIndex g j))

theorem edge_image (g : Symmetry.Index) (s : State) :
    edgeRead (Symmetry.act g s) = edgeImage g (edgeRead s) := by
  funext j
  have hb := Fto.Construct23.SliceSignature.pos_edge g j
  change 24 ≤ (Symmetry.pos g (edgeSite j)).val ∧
    (Symmetry.pos g (edgeSite j)).val < 36 at hb
  have hk : Symmetry.pos g (edgeSite j) = edgeSite (edgeIndex g j) := by
    apply Fin.ext
    change (Symmetry.pos g (edgeSite j)).val =
      (24 + ((Symmetry.pos g (edgeSite j)).val - 24)) % 60
    omega
  change Symmetry.col g (s (Symmetry.pos g (edgeSite j))) =
    Symmetry.col g (s (edgeSite (edgeIndex g j)))
  rw [hk]

theorem edge_transport (g : Symmetry.Index) {s t : State}
    (h : edgeRead s = edgeRead t) :
    edgeRead (Symmetry.act g s) = edgeRead (Symmetry.act g t) := by
  rw [edge_image, edge_image, h]

/-- The twelve readings used by the finite selector. These are independent
    of the freely varying corner core. -/
def signature : Family → Fin 12 → Nat
  | .inl i => edgeRead (controlState i)
  | .inr i => Fto.Construct23.MixedSliceTranslations.reference i

theorem signature_link (i : Family) (c : Shell.Index) :
    edgeRead (family i c) = signature i := by
  cases i with
  | inl i => exact edge_control i c
  | inr i =>
    change edgeRead (Fto.Construct23.MixedSliceTranslations.point (i,c)) = _
    rw [edges_agree]
    exact Fto.Construct23.MixedSliceTranslations.edge_point i c

private theorem bounded_legal {s : State} (h : legal s) : ∀ i, s i < 60 := by
  obtain ⟨w,hw⟩ := h
  rw [← hw]
  have hs : ∀ i, solved i < 60 := by decide +kernel
  suffices ∀ (w : List Move) (s : State), (∀ i, s i < 60) →
      ∀ i, run s w i < 60 from this w solved hs
  intro w
  induction w with
  | nil => exact fun _ h => h
  | cons m w ih => exact fun s h => ih (step s m) (fun i => h (src m i))

/-- Select one source family and paired frame per output row. If the
    transformed physical edge readings separate the rows, all their
    corner cores remain distinct. The selection may omit collisions. -/
noncomputable def transported {T : Type} (pick : T → Symmetry.Index × Family)
    (z : T × Shell.Index) : State :=
  Symmetry.act (pick z.1).1 (family (pick z.1).2 z.2)

theorem transported_inj {T : Type} (pick : T → Symmetry.Index × Family)
    (sep : Function.Injective (fun x =>
      edgeRead (Symmetry.act (pick x).1 (family (pick x).2 0)))) :
    Function.Injective (transported pick) := by
  rintro ⟨x,c⟩ ⟨y,d⟩ he
  have hxy : x = y := by
    apply sep
    exact (edge_transport _ (family_edge _ 0 c)).trans
      ((congrArg edgeRead he).trans (edge_transport _ (family_edge _ d 0)))
  subst y
  have h : family (pick x).2 c = family (pick x).2 d := by
    have hh := congrArg (Symmetry.act
      (Fto.Construct23.SymmetryInverse.inverseIndex (pick x).1)) he
    change Symmetry.act _ (Symmetry.act _ _) =
      Symmetry.act _ (Symmetry.act _ _) at hh
    rw [Fto.Construct23.SymmetryInverse.undo_action _ _
        (bounded_legal (family_spec _ _).1),
      Fto.Construct23.SymmetryInverse.undo_action _ _
        (bounded_legal (family_spec _ _).1)] at hh
    exact hh
  have hc : c = d := congrArg Prod.snd
    (family_inj (show (fun z : Family × Shell.Index => family z.1 z.2)
      ((pick x).2,c) = (fun z : Family × Shell.Index => family z.1 z.2)
      ((pick x).2,d) from h))
  exact Prod.ext rfl hc

theorem transported_spec {T : Type} (pick : T → Symmetry.Index × Family)
    (z : T × Shell.Index) : legal (transported pick z) ∧
      within (transported pick z) 23 :=
  by
    change legal (Symmetry.act (pick z.1).1 (family (pick z.1).2 z.2)) ∧
      within (Symmetry.act (pick z.1).1 (family (pick z.1).2 z.2)) 23
    have h := Fto.Construct23.SymmetryLegalTransfer.paired_transfer
      (family_spec (pick z.1).2 z.2).1 (pick z.1).1 23
    have hi := Fto.Construct23.SymmetryLegalTransfer.paired_transfer
      h.1 (Fto.Construct23.SymmetryInverse.inverseIndex (pick z.1).1) 23
    rw [Fto.Construct23.SymmetryInverse.undo_action _ _
      (bounded_legal (family_spec (pick z.1).2 z.2).1)] at hi
    exact ⟨h.1, hi.2 (family_spec _ _).2.2⟩

theorem selected_inj {T : Type} (pick : T → Symmetry.Index × Family)
    (sep : Function.Injective (fun x => edgeImage (pick x).1 (signature (pick x).2))) :
    Function.Injective (transported pick) := by
  apply transported_inj
  intro x y h
  apply sep
  simpa only [edge_image, signature_link] using h

#print axioms edge_transport
#print axioms edge_image
#print axioms transported_inj
#print axioms transported_spec
#print axioms selected_inj
end Fto.Construct23.MultiTritSymmetry
