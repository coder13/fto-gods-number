import MixedSliceRecognition
import SelectedTritPortfolio

/-! Add the physically recognized continuations to an existing portfolio.
    Each continuation retains its own price, including under later exits. -/
namespace Fto.Construct23.MixedPricedPortfolio
open Fto Fto.Fibre Fto.Algebra Fto.Lower Fto.Lower.LegalCoordinates
open Fto.Lower.LegalCentrePalettes Fto.Construct23.NativeSliceBody
open Fto.Construct23.Guard221Symmetry
open Fto.Construct23.MixedSliceTranslations Fto.Construct23.MixedSliceRecognition
open Fto.Construct23.FixedBodyPortfolio Fto.Construct23.NamedSlicePortfolio
open Fto.Construct23.SelectedTritPortfolio

noncomputable section

def known (s : State) (d : Nat) : Prop :=
  ∃ z : Fin 81 × Shell.Index, point z = s ∧ 16 + (suffix z.1).length ≤ d

theorem sound {s : State} {d : Nat} (h : known s d) : within s d := by
  obtain ⟨z,hz,hd⟩ := h
  rw [← hz]
  exact weaken (point_priced z).2.2 hd

/-- The budget filter is exact for this certificate, even when another
    portfolio certifies the same state at a different price. -/
theorem known_iff (s : State) (d : Nat) : known s d ↔
    ∃ a : Fin 81, edgeRead s = reference a ∧
      fits (run s (Fto.Construct23.ArrivalUnion.back (suffix a))) ∧
      16 + (suffix a).length ≤ d := by
  constructor
  · rintro ⟨⟨a,c⟩,hz,hd⟩
    refine ⟨a,?_,?_,hd⟩
    · exact (congrArg edgeRead hz).symm.trans (edge_point a c)
    · have h := (image_iff s).1 ⟨(a,c),hz⟩
      -- Identify the owner of the edge reading.
      obtain ⟨b,hb,hf⟩ := h
      have e : b = a := owner_unique hb ((congrArg edgeRead hz).symm.trans (edge_point a c))
      rw [e] at hf
      exact hf
  · rintro ⟨a,he,hf,hd⟩
    obtain ⟨c,hc⟩ := (Fto.Construct23.NativeSliceBody.fit_exact _).1 hf
    refine ⟨(a,c),?_,hd⟩
    change run (Fto.Construct23.WeakSliceFiber.state
      (Fto.Construct23.WeakSliceCore.middle c)) (suffix a) = s
    rw [← hc, Fto.Construct23.ArrivalUnion.undo_right]

/-- Within this catalogue the price of a physical point is unique.
    This is a catalogue price, not a claim of optimal puzzle distance. -/
theorem known_at (z : Fin 81 × Shell.Index) (d : Nat) :
    known (point z) d ↔ 16 + (suffix z.1).length ≤ d := by
  constructor
  · rintro ⟨y,hy,hd⟩
    have e : y = z := point_injective hy
    simpa only [e] using hd
  · intro h
    exact ⟨z,rfl,h⟩

/-- Flatten the catalogue for cardinal comparison without enumerating it. -/
def flat (z : Fin 81 × Shell.Index) : Fin 933120 :=
  ⟨z.1.val * 11520 + z.2.val, by
    have := z.1.isLt
    have := z.2.isLt
    omega⟩

theorem flat_injective : Function.Injective flat := by
  intro x y h
  have he := congrArg Fin.val h
  change x.1.val * 11520 + x.2.val = y.1.val * 11520 + y.2.val at he
  have hx := x.2.isLt
  have hy := y.2.isLt
  have ha : x.1 = y.1 := Fin.ext (by omega)
  have hb : x.2 = y.2 := Fin.ext (by omega)
  exact Prod.ext ha hb

private theorem fin_bound {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hn : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have h := hn.length_le_of_subset (show (List.finRange n).map f ⊆ List.finRange m from
    fun x _ => List.mem_finRange x)
  simpa only [List.length_map, List.length_finRange] using h

/-- Even all priced continuations in this catalogue cannot cover the
    literal named slice in one frame. This is a catalogue obstruction. -/
theorem not_full_slice :
    ¬ (∀ s, legal s → sliceMatch named s → ∃ z : Fin 81 × Shell.Index, point z = s) := by
  classical
  intro all
  have ex (e : Fin 239500800) : ∃ z : Fin 81 × Shell.Index,
      point z = Fto.Construct23.SelectedTritPortfolio.basePoint (0,e) := by
    obtain ⟨hl,hs⟩ := Fto.Construct23.SelectedTritPortfolio.basePoint_valid (0,e)
    exact all _ hl hs
  let f := fun e => flat (Classical.choose (ex e))
  have hf : Function.Injective f := by
    intro e d h
    have hz := flat_injective h
    have hp := (Classical.choose_spec (ex e)).symm.trans
      ((congrArg point hz).trans (Classical.choose_spec (ex d)))
    have hp' := Fto.Construct23.SelectedTritPortfolio.basePoint_injective hp
    exact congrArg Prod.snd hp'
  have := fin_bound f hf
  omega

/-- The empty continuation is precisely the previously certified trit
    family. All other continuations are disjoint from it. -/
theorem base_point (c : Shell.Index) : point (0,c) =
    Fto.Construct23.WeakSliceFiber.state (Fto.Construct23.WeakSliceCore.middle c) := rfl

def extra (s : State) (d : Nat) : Prop :=
  ∃ a : Fin 81, a ≠ 0 ∧ ∃ c : Shell.Index,
    point (a,c) = s ∧ 16 + (suffix a).length ≤ d

theorem base_known {s : State} {d : Nat}
    (h : Fto.Construct23.SelectedTritPortfolio.tritKnown s d) : known s d := by
  obtain ⟨c,hc,hd⟩ := h
  exact ⟨(0,c),(base_point c).trans hc,by
    change 16 + 0 ≤ d
    exact hd⟩

theorem split_known (s : State) (d : Nat) :
    known s d ↔ Fto.Construct23.SelectedTritPortfolio.tritKnown s d ∨ extra s d := by
  constructor
  · rintro ⟨⟨a,c⟩,hc,hd⟩
    by_cases ha : a = 0
    · subst a
      exact Or.inl ⟨c,(base_point c).symm.trans hc,hd⟩
    · exact Or.inr ⟨a,ha,c,hc,hd⟩
  · intro h
    rcases h with h | ⟨a,_,c,hc,hd⟩
    · exact base_known h
    · exact ⟨(a,c),hc,hd⟩

theorem extra_disjoint (s : State) (d e : Nat) :
    extra s d → ¬ Fto.Construct23.SelectedTritPortfolio.tritKnown s e := by
  rintro ⟨a,ha,c,hc,_⟩ ⟨b,hb,_⟩
  have eq : (a,c) = (0,b) := point_injective
    (hc.trans (hb.symm.trans (base_point b).symm))
  exact ha (congrArg Prod.fst eq)

/-- Number of distinct certified fixed-frame states at each price. -/
def eligible (d : Nat) : List (Fin 81) :=
  (List.finRange 81).filter (fun a => 16 + (suffix a).length ≤ d)

theorem eligible_counts :
    (List.range 8).map (fun n => (eligible (16 + n)).length) =
      [1,1,1,3,13,41,73,81] := by decide +kernel

theorem eligible_nodup (d : Nat) : (eligible d).Nodup :=
  (List.nodup_finRange _).filter _

theorem mem_eligible (d : Nat) (a : Fin 81) :
    a ∈ eligible d ↔ 16 + (suffix a).length ≤ d := by
  simp [eligible]

def extend {X E : Type} (P : Panel X E) : Panel X E where
  body := P.body
  known := fun x d i => P.known x d i ∨ known (join (P.body x) (corner i)) d
  sound := by
    intro x d i hl h
    exact h.elim (P.sound x d i hl) sound
  valid := P.valid
  exit := P.exit
  next := P.next
  rank := P.rank
  symmetry := P.symmetry
  aligned := P.aligned

/-- Both the exit and the continuation are charged. -/
theorem exit_to_mixed {X E : Type} (P : Panel X E) (k : Nat) (x : X)
    (i : Fin 11520) (e : E) (hv : P.valid x e i)
    (hc : (P.exit x e).length ≤ k)
    (hm : known (join (P.body (P.next x e)) (corner (P.rank x e i))
      ) (k - (P.exit x e).length)) : hit (extend P) k x i e :=
  ⟨hv,hc,Or.inr hm⟩

theorem aligned_extend {E : Type}
    (P : Panel (Fin 369600 × Fin 239500800) E)
    (ha : aligned named sample P) : aligned named sample (extend P) := ha

/-- Exact remaining obligation after adding the priced family and all
    affordable panel exits. No assumption of full-slice coverage. -/
theorem extended_criterion {E : Type}
    (P : Panel (Fin 369600 × Fin 239500800) E)
    (ha : aligned named sample P) (k : Nat) :
    (∀ q e i, hole (extend P) k (q,e) i →
      within (join (bodyAt (fiber named sample q) e) (corner i)) k) ↔
      (∀ s, legal s → sliceMatch named s → within s k) :=
  canonical_criterion named sample sample_ok (extend P) (aligned_extend P ha) k

#print axioms sound
#print axioms known_iff
#print axioms flat_injective
#print axioms not_full_slice
#print axioms known_at
#print axioms split_known
#print axioms extra_disjoint
#print axioms eligible_counts
#print axioms exit_to_mixed
#print axioms extended_criterion
end
end Fto.Construct23.MixedPricedPortfolio
