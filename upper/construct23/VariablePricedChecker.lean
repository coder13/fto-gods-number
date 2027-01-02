import VariableCheckerAnchor

/-! Individually priced checkerboard words with charged outer segments.
    A route retains the legal physical anchor and the final frame. -/
namespace Fto.Construct23.VariablePricedChecker
open Fto Fto.Algebra Fto.Construct23.VariableCheckerAnchor
open Fto.Construct23.ArrivalUnion Fto.Construct23.WholeSliceCornerBank

structure Route where
  d : Nat
  anchor : Anchor d
  pre : List Move
  middle : List Shift
  post : List Move
  frame : Symmetry.Index

def cost (r : Route) := r.d + r.pre.length + r.middle.length + r.post.length

noncomputable def dest (r : Route) : State :=
  Symmetry.act r.frame
    (run r.anchor.val (r.pre ++ r.middle.map move ++ r.post))

private theorem after_cost {s : State} {n : Nat} (h : within s n)
    (w : List Move) : within (run s w) (n + w.length) := by
  obtain ⟨v,hv,hg⟩ := h
  refine ⟨back w ++ v, ?_, ?_⟩
  · rw [List.length_append, back_length]
    omega
  · rw [run_append, ArrivalUnion.undo]
    exact hg

theorem dest_spec (r : Route) : legal (dest r) ∧ within (dest r) (cost r) := by
  let w := r.pre ++ r.middle.map move ++ r.post
  have hl := legal_run r.anchor.property.1 w
  have hw := paired_within hl r.frame (after_cost r.anchor.property.2 w)
  have hc : r.d + w.length = cost r := by
    simp only [w, List.length_append, List.length_map, cost]
    omega
  exact ⟨(Fto.Construct23.SymmetryLegalTransfer.paired_transfer hl r.frame
      (cost r)).1, hc ▸ hw⟩

/-- If the outer segments and frame are fixed, distinct labelled
    checkerboard actions remain distinct on any legal anchor. -/
theorem middle_injective {I : Type} {d : Nat} (a : Anchor d)
    (pre post : List Move) (g : Symmetry.Index) (u : I → List Shift)
    (hu : Function.Injective (fun i => (cWord (u i), eWord (u i)))) :
    Function.Injective (fun i =>
      Symmetry.act g (run a.val (pre ++ (u i).map move ++ post))) := by
  intro i j h
  have hl := legal_run a.property.1 (pre ++ (u i).map move ++ post)
  have hr := legal_run a.property.1 (pre ++ (u j).map move ++ post)
  have hh := congrArg (Symmetry.act (Fto.Construct23.SymmetryInverse.inverseIndex g)) h
  rw [Fto.Construct23.SymmetryInverse.undo_action _ _ (Symmetry.legal_labels hl),
    Fto.Construct23.SymmetryInverse.undo_action _ _ (Symmetry.legal_labels hr)] at hh
  have hh' := congrArg (fun s => run s (back post)) hh
  simp only [run_append, ArrivalUnion.undo] at hh'
  have hk := (Fto.Construct23.BOrbitKey.legal_key
    (legal_run a.property.1 pre)).1 hh'
  exact hu (Prod.ext hk.1 hk.2)

/-- The middle words from the existing checkerboard catalogue can be
    used without paying a uniform eleven turns. -/
theorem catalog_injective {d : Nat} (a : Anchor d) (pre post : List Move)
    (g : Symmetry.Index) :
    Function.Injective (fun z : Shell.Index × Edge =>
      Symmetry.act g (run a.val
        (pre ++ ((Fto.Construct23.FullBPhysical.wordAt z.1 z.2).map move) ++ post))) := by
  apply middle_injective
  intro x y h
  have hc : x.1 = y.1 := by
    apply Fto.Construct23.FingerprintOrdering.key_injective
    change Fto.Construct23.FingerprintFinite.key (Shell.perm x.1) =
      Fto.Construct23.FingerprintFinite.key (Shell.perm y.1)
    have hh := congrArg Prod.fst h
    rw [← (Fto.Construct23.FullBPhysical.wordAt_spec x.1 x.2).2.1,
      ← (Fto.Construct23.FullBPhysical.wordAt_spec y.1 y.2).2.1]
    exact congrArg Fto.Construct23.FingerprintFinite.key hh
  have he : x.2 = y.2 := by
    have hh := congrArg Prod.snd h
    simpa only [(Fto.Construct23.FullBPhysical.wordAt_spec x.1 x.2).2.2,
      (Fto.Construct23.FullBPhysical.wordAt_spec y.1 y.2).2.2] using hh
  exact Prod.ext hc he

/-- Mixed physical arrivals may have different anchors, checkerboard
    words and costs. Coverage still requires a complete separated
    corner catalogue at every canonical base. -/
theorem whole_slice (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position)
    (ht : Fto.Construct23.Guard221Symmetry.sliceMatch p t.val) (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ r : Fin 11520 → Route,
        (∀ i, cost (r i) ≤ k) ∧
        (∀ i, Fto.Fibre.sameBase (dest (r i))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) ∧
        (∀ i j, Fto.Fibre.sameCorners (dest (r i)) (dest (r j)) → i = j)) :
    ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s → within s k := by
  apply whole_slice_from_arrivals ht k
  intro q e
  obtain ⟨r,hc,hb,hs⟩ := supply q e
  exact ⟨fun i => dest (r i), fun _ => [], fun _ => k,
    fun i => (dest_spec (r i)).1,
    fun i => weaken (dest_spec (r i)).2 (hc i), hb, hs,
    by intro i; simp⟩

#print axioms dest_spec
#print axioms middle_injective
#print axioms catalog_injective
#print axioms whole_slice
end Fto.Construct23.VariablePricedChecker
