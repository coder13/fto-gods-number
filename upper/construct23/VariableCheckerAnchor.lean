import VariableAnchorSlice
import BOrbitKey

/-! A full checkerboard orbit from any priced legal physical anchor. -/
namespace Fto.Construct23.VariableCheckerAnchor
open Fto Fto.Algebra
open Fto.Construct23.FullBPhysical
open Fto.Construct23.VariableAnchorSlice Fto.Construct23.ArrivalUnion

abbrev Anchor (d : Nat) := {s : State // legal s ∧ within s d}

noncomputable def point {d : Nat} (a : Anchor d) (c : Shell.Index) (e : Edge) : State :=
  run a.val ((wordAt c e).map move)

theorem point_legal {d : Nat} (a : Anchor d) (c : Shell.Index) (e : Edge) :
    legal (point a c e) := legal_run a.property.1 _

theorem point_cost {d : Nat} (a : Anchor d) (c : Shell.Index) (e : Edge) :
    within (point a c e) (d+11) := by
  obtain ⟨v,hv,hg⟩ := a.property.2
  refine ⟨back ((wordAt c e).map move) ++ v, ?_, ?_⟩
  · rw [List.length_append, back_length, List.length_map]
    have := (wordAt_spec c e).1
    omega
  · rw [point, run_append, ArrivalUnion.undo]
    exact hg

/-- The two tip stickers distinguish the corner action on every legal
    anchor, while the edge trits are distinguished by the edge labels. -/
theorem point_injective {d : Nat} (a : Anchor d) :
    Function.Injective (fun z : Shell.Index × Edge => point a z.1 z.2) := by
  rintro ⟨c,e⟩ ⟨f,h⟩ he
  have hk := (Fto.Construct23.BOrbitKey.legal_key a.property.1).1 he
  have hc : c = f := by
    apply Fto.Construct23.FingerprintOrdering.key_injective
    change Fto.Construct23.FingerprintFinite.key (Shell.perm c) =
      Fto.Construct23.FingerprintFinite.key (Shell.perm f)
    rw [← (wordAt_spec c e).2.1, ← (wordAt_spec f h).2.1, hk.1]
  have hd : e = h := (wordAt_spec c e).2.2.symm.trans
    (hk.2.trans (wordAt_spec f h).2.2)
  exact Prod.ext hc hd

abbrev FamilyIndex (d : Nat) := Anchor d × Edge

noncomputable def family {d : Nat} (a : FamilyIndex d) (c : Shell.Index) : State :=
  point a.1 c a.2

theorem family_legal {d : Nat} (a : FamilyIndex d) (c : Shell.Index) :
    legal (family a c) := point_legal a.1 c a.2

theorem family_cost {d : Nat} (a : FamilyIndex d) (c : Shell.Index) :
    within (family a c) (d+11) := point_cost a.1 c a.2

theorem family_injective {d : Nat} (a : FamilyIndex d) :
    Function.Injective (family a) := by
  intro c f h
  exact congrArg Prod.fst (point_injective a.1
    (show point a.1 (c,a.2).1 (c,a.2).2 = point a.1 (f,a.2).1 (f,a.2).2 from h))

/-- Fixing the edge trit does not fix all centers. In particular, the
    whole-base hypothesis cannot simply be inferred from the B action. -/
theorem solved_core_base_diff {d : Nat} (a : Anchor d) (ha : a.val = solved)
    (e : Edge) : ¬ Fto.Fibre.sameBase (point a 0 e) (point a 1 e) := by
  intro h
  have hj : 24 ≤ (tipSite 2 1).val := by decide +kernel
  have hh := h (tipSite 2 1) hj
  change run a.val ((wordAt 0 e).map move) (tipSite 2 1) =
    run a.val ((wordAt 1 e).map move) (tipSite 2 1) at hh
  rw [tips, tips, (wordAt_spec 0 e).2.1, (wordAt_spec 1 e).2.1, ha] at hh
  exact (by decide +kernel :
    solved (tipSite 2 (Shell.perm 0 1)) ≠
      solved (tipSite 2 (Shell.perm 1 1))) hh

/-- Allow each corner to use a different legal anchor, trit, exit and
    frame. The physical corner separation is checked after transport.
    This form permits mixtures when one entire orbit fails the base guard. -/
theorem whole_slice_mixed (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position)
    (ht : Fto.Construct23.Guard221Symmetry.sliceMatch p t.val) (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (d : Fin 11520 → Nat) (a : (i : Fin 11520) → Anchor (d i))
          (c : Fin 11520 → Shell.Index) (r : Fin 11520 → Edge)
          (w : Fin 11520 → List Move) (g : Fin 11520 → Symmetry.Index),
        (∀ i, (d i + 11) + (w i).length ≤ k) ∧
        (∀ i, Fto.Fibre.sameBase
          (Symmetry.act (g i) (run (point (a i) (c i) (r i)) (w i)))
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) ∧
        (∀ i j, Fto.Fibre.sameCorners
          (Symmetry.act (g i) (run (point (a i) (c i) (r i)) (w i)))
          (Symmetry.act (g j) (run (point (a j) (c j) (r j)) (w j))) → i = j)) :
    ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s → within s k := by
  apply Fto.Construct23.WholeSliceCornerBank.whole_slice_from_paired ht k
  intro q e
  obtain ⟨d,a,c,r,w,g,hcost,hbase,hsep⟩ := supply q e
  exact ⟨fun i => point (a i) (c i) (r i), w, g, fun i => d i + 11,
    fun i => point_legal (a i) (c i) (r i),
    fun i => point_cost (a i) (c i) (r i), hbase, hsep,
    fun i => by
      change (w i).length + (d i + 11) ≤ k
      have := hcost i
      omega⟩

/-- One sufficient condition for a named slice using variable legal
    anchors. Each base gets an affordable arrival of a full corner orbit.
    The alignment and supply remain explicit hypotheses. -/
theorem whole_slice (p : Fto.Construct23.Guard221Symmetry.Slice)
    (t : Fto.Lower.LegalCoordinates.Position)
    (ht : Fto.Construct23.Guard221Symmetry.sliceMatch p t.val)
    (d k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (a : FamilyIndex d) (w : List Move) (g : Symmetry.Index),
        (d+11) + w.length ≤ k ∧
        ∀ c, Fto.Fibre.sameBase
          (arrival family a w g c)
          (Fto.Construct23.NamedSlicePortfolio.bodyAt
            (Fto.Construct23.NamedSlicePortfolio.fiber p t q) e)) :
    ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s → within s k :=
  Fto.Construct23.VariableAnchorSlice.whole_slice family (fun _ => d+11)
    p t ht k family_legal family_cost family_injective supply

#print axioms point_injective
#print axioms point_cost
#print axioms solved_core_base_diff
#print axioms whole_slice
#print axioms whole_slice_mixed
end Fto.Construct23.VariableCheckerAnchor
