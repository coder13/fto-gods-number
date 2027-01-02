import TwoPricedRuns
import Guard221Symmetry
import SelectedTritPortfolio

/-! Exact finite recognition for a fixed catalogue of head/gap words.
    Both checkerboard runs are independently priced in the physical frame. -/
namespace Fto.Construct23.FiniteTwoRunSupply
open Fto Fto.Algebra Fto.Construct23.TwoPricedRuns
open Fto.Construct23.BOrbitForest Fto.Construct23.ArrivalUnion

abbrev Template := List Move × List Move

def recognized (rs : List Template) (k : Nat) (s : State) : Prop :=
  ∃ r ∈ rs, ∃ z z' : Key, ∃ d e : Fin (k+1),
    shortKey d.val z ∧ shortKey e.val z' ∧
    r.1.length + d.val + r.2.length + e.val ≤ k ∧
    join solved r.1 r.2 z z' = s

def physical (rs : List Template) (k : Nat) (s : State) : Prop :=
  ∃ r ∈ rs, route solved s r.1 r.2 k

/-- The finite-key recognizer is exact for these templates. It makes no
    completeness claim for routes with other heads, gaps or board orders. -/
theorem recognized_iff (rs : List Template) (k : Nat) (s : State) :
    recognized rs k s ↔ physical rs k s := by
  have hs : legal solved := ⟨[],rfl⟩
  constructor
  · rintro ⟨r,hr,z,z',d,e,hz,hz',hc,he⟩
    exact ⟨r,hr,(route_iff hs s r.1 r.2 k).2
      ⟨z,z',d.val,e.val,hz,hz',hc,he⟩⟩
  · rintro ⟨r,hr,hw⟩
    obtain ⟨z,z',d,e,hz,hz',hc,he⟩ := (route_iff hs s r.1 r.2 k).1 hw
    have hd : d < k+1 := by omega
    have he' : e < k+1 := by omega
    exact ⟨r,hr,z,z',⟨d,hd⟩,⟨e,he'⟩,hz,hz',hc,he⟩

theorem recognized_within {rs : List Template} {k : Nat} {s : State}
    (h : recognized rs k s) : legal s ∧ within s k := by
  obtain ⟨r,_,hw⟩ := (recognized_iff rs k s).1 h
  obtain ⟨u,v,_,_,_,he⟩ := hw
  have hl : legal solved := ⟨[],rfl⟩
  refine ⟨?_,route_bound r.1 r.2 (show route solved s r.1 r.2 k from ?_)
    (show within solved 0 from ⟨[],by simp,solved_goal⟩)⟩
  · rw [← he]
    exact legal_run (legal_run (legal_run (legal_run hl _) _) _) _
  · exact ⟨u,v,by assumption,by assumption,by assumption,he⟩

/-- The missing premise is an actual key supply for every state of the
    named slice. The template list is fixed before the target is chosen. -/
theorem slice_bound (p : Fto.Construct23.Guard221Symmetry.Slice)
    (rs : List Template) (k : Nat)
    (supply : ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s →
      recognized rs k s) :
    ∀ s, legal s → Fto.Construct23.Guard221Symmetry.sliceMatch p s → within s k :=
  fun s hl hm => (recognized_within (supply s hl hm)).2

/-- Even granting all pairs of B keys at zero cost, a fixed collection of
    head/gap templates needs at least 102 entries to reach one representative
    of every base of the named slice. No symmetry transports are implicit. -/
private def pack {n : Nat} (a : Fin n × Key × Key) : Fin (n * 870712934400) :=
  ⟨a.1.val * 870712934400 +
    (a.2.1.1.val * 81 + a.2.1.2.val) * 933120 +
    (a.2.2.1.val * 81 + a.2.2.2.val), by
    have := a.1.isLt
    have := a.2.1.1.isLt
    have := a.2.1.2.isLt
    have := a.2.2.1.isLt
    have := a.2.2.2.isLt
    omega⟩

private theorem pack_injective {n : Nat} : Function.Injective (@pack n) := by
  intro a b h
  have he := congrArg Fin.val h
  change a.1.val * 870712934400 + (a.2.1.1.val * 81 + a.2.1.2.val) * 933120 +
    (a.2.2.1.val * 81 + a.2.2.2.val) =
    b.1.val * 870712934400 + (b.2.1.1.val * 81 + b.2.1.2.val) * 933120 +
    (b.2.2.1.val * 81 + b.2.2.2.val) at he
  have := a.2.1.1.isLt
  have := a.2.1.2.isLt
  have := a.2.2.1.isLt
  have := a.2.2.2.isLt
  have := b.2.1.1.isLt
  have := b.2.1.2.isLt
  have := b.2.2.1.isLt
  have := b.2.2.2.isLt
  have h1 : a.1 = b.1 := Fin.ext (by omega)
  have h2 : a.2.1.1 = b.2.1.1 := Fin.ext (by omega)
  have h3 : a.2.1.2 = b.2.1.2 := Fin.ext (by omega)
  have h4 : a.2.2.1 = b.2.2.1 := Fin.ext (by omega)
  have h5 : a.2.2.2 = b.2.2.2 := Fin.ext (by omega)
  exact Prod.ext h1 (Prod.ext (Prod.ext h2 h3) (Prod.ext h4 h5))

private theorem fin_bound {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hn : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have h := hn.length_le_of_subset (show (List.finRange n).map f ⊆ List.finRange m from
    fun x _ => List.mem_finRange x)
  simpa only [List.length_map, List.length_finRange] using h

theorem template_lower_bound {n : Nat} (r : Fin n → Template)
    (supply : ∀ x : Fin 369600 × Fin 239500800,
      ∃ i : Fin n, ∃ z z' : Key, join solved (r i).1 (r i).2 z z' =
        Fto.Construct23.SelectedTritPortfolio.basePoint x) :
    102 ≤ n := by
  classical
  let i := fun x => Classical.choose (supply x)
  let z := fun x => Classical.choose (Classical.choose_spec (supply x))
  let z' := fun x => Classical.choose
    (Classical.choose_spec (Classical.choose_spec (supply x)))
  have he (x) : join solved (r (i x)).1 (r (i x)).2 (z x) (z' x) =
      Fto.Construct23.SelectedTritPortfolio.basePoint x :=
    Classical.choose_spec (Classical.choose_spec (Classical.choose_spec (supply x)))
  let f := fun x => (i x, z x, z' x)
  have hf : Function.Injective f := by
    intro x y h
    have hh : join solved (r (i x)).1 (r (i x)).2 (z x) (z' x) =
        join solved (r (i y)).1 (r (i y)).2 (z y) (z' y) := by
      exact congrArg (fun a : Fin n × Key × Key =>
        join solved (r a.1).1 (r a.1).2 a.2.1 a.2.2) h
    exact Fto.Construct23.SelectedTritPortfolio.basePoint_injective
      ((he x).symm.trans (hh.trans (he y)))
  let baseIndex := fun x : Fin 88519495680000 =>
    (⟨x.val / 239500800, by have := x.isLt; omega⟩ : Fin 369600)
  let edgeIndex := fun x : Fin 88519495680000 =>
    (⟨x.val % 239500800, by omega⟩ : Fin 239500800)
  have hi : Function.Injective (fun x => (baseIndex x, edgeIndex x)) := by
    intro x y h
    have h1 := congrArg (fun a : Fin 369600 × Fin 239500800 => a.1.val) h
    have h2 := congrArg (fun a : Fin 369600 × Fin 239500800 => a.2.val) h
    change x.val / 239500800 = y.val / 239500800 at h1
    change x.val % 239500800 = y.val % 239500800 at h2
    apply Fin.ext
    omega
  have hc := fin_bound (fun x => pack (f (baseIndex x, edgeIndex x)))
    (pack_injective.comp (hf.comp hi))
  omega

#print axioms recognized_iff
#print axioms recognized_within
#print axioms slice_bound
#print axioms template_lower_bound
end Fto.Construct23.FiniteTwoRunSupply
