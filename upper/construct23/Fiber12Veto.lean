import Fiber12Sources

/-! A kernel-checked capacity veto for the pinned source bank on fiber 12.
    This does not bound other routes or establish a distance lower bound. -/
namespace Fto.Construct23.Fiber12Veto
open Fto Fto.Algebra Fto.Construct23.CenterFiberGeneral
open Fto.Construct23.Fiber12Scope Fto.Construct23.Fiber12Sources
open Fto.Construct23.ProjectedPalette
noncomputable section

private theorem fin_injection_le {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hn : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have hl := hn.length_le_of_subset
    (l₂ := List.finRange m) (by intro a ha; exact List.mem_finRange a)
  simpa only [List.length_map, List.length_finRange] using hl

private def bigIndex (n : Fin 2759049216000) : CenterFixedFiber.Index :=
  (⟨n.val / 11520, by have := n.isLt; omega⟩,
   ⟨n.val % 11520, by omega⟩)

private theorem bigIndex_inj : Function.Injective bigIndex := by
  intro a b h
  have h₁ : a.val / 11520 = b.val / 11520 := congrArg (fun p => p.1.val) h
  have h₂ : a.val % 11520 = b.val % 11520 := congrArg (fun p => p.2.val) h
  apply Fin.ext
  omega

private abbrev Small := Fin 2 × (Shell.Index × Edge)

private def smallCode (p : Small) : Fin 1866240 :=
  ⟨p.1.val * 933120 + p.2.1.val * 81 + p.2.2.val, by
    have h₁ := p.1.isLt
    have h₂ := p.2.1.isLt
    have h₃ := p.2.2.isLt
    omega⟩

private theorem smallCode_inj : Function.Injective smallCode := by
  intro a b h
  have hv : a.1.val * 933120 + a.2.1.val * 81 + a.2.2.val =
      b.1.val * 933120 + b.2.1.val * 81 + b.2.2.val :=
    congrArg Fin.val h
  have ha₁ := a.1.isLt
  have ha₂ := a.2.1.isLt
  have ha₃ := a.2.2.isLt
  have hb₁ := b.1.isLt
  have hb₂ := b.2.1.isLt
  have hb₃ := b.2.2.isLt
  apply Prod.ext
  · apply Fin.ext
    omega
  · apply Prod.ext <;> apply Fin.ext <;> omega

private def smallSource (j : Fin 2) : Fin 15 := if j = 0 then 4 else 12

/-- Even allowing every B key of every pinned source cannot cover this
    physical fiber. The source filter reduces the possible keys to two banks
    of 933120 entries. No assumption about disjointness is needed. -/
theorem pinned_bank_incomplete :
    ¬ (∀ s : Fiber ⟨target, target_scope.1⟩,
      ∃ (i : Fin 15) (z : Shell.Index × Edge), pointAt i z = s.val.val) := by
  intro covers
  have hit (s : Fiber ⟨target, target_scope.1⟩) :
      ∃ p : Small, pointAt (smallSource p.1) p.2 = s.val.val := by
    obtain ⟨i,z,h⟩ := covers s
    have hc : centers (pointAt i z) target := h ▸ s.property
    rcases bank_filter i z hc with hi | hi
    · exact ⟨(0,z), by simpa [smallSource, hi] using h⟩
    · exact ⟨(1,z), by simpa [smallSource, hi] using h⟩
  let f := Classical.choose fiber_scope
  have hf : Function.Injective f := (Classical.choose_spec fiber_scope).1
  let pick (n : Fin 2759049216000) : Small :=
    Classical.choose (hit (f (bigIndex n)))
  have hp (n : Fin 2759049216000) :
      pointAt (smallSource (pick n).1) (pick n).2 =
        (f (bigIndex n)).val.val :=
    Classical.choose_spec (hit (f (bigIndex n)))
  have hinj : Function.Injective (fun n => smallCode (pick n)) := by
    intro a b hab
    have he := smallCode_inj hab
    have hs : (f (bigIndex a)).val.val = (f (bigIndex b)).val.val :=
      (hp a).symm.trans ((congrArg (fun p : Small => pointAt (smallSource p.1) p.2) he).trans (hp b))
    apply bigIndex_inj
    apply hf
    exact Subtype.ext (Subtype.ext hs)
  have bad := fin_injection_le _ hinj
  omega

#print axioms pinned_bank_incomplete
end
end Fto.Construct23.Fiber12Veto
