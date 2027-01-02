import NamedSlicePortfolio
import SelectedTritLink

/-! Link the already certified selected-trit family to the named-slice
coordinates. The embedding is noncomputable and supplies no full-slice cover. -/
namespace Fto.Construct23.SelectedTritPortfolio
open Fto Fto.Fibre Fto.Lower.LegalCoordinates Fto.Construct23.Guard221Symmetry
open Fto.Construct23.NamedSlicePortfolio Fto.Construct23.WeakSliceFiber
open Fto.Construct23.WeakSliceCore Fto.Construct23.SelectedTritLink
open Fto.Construct23.FixedBodyPortfolio
noncomputable section
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def named : Slice := ⟨false, color⟩

theorem slice_equiv (s : State) : sliceMatch named s ↔ inSlice s := by
  have h : ∀ j, Fto.Construct23.GuardSideCodec.slot false j = slot j := by
    decide +kernel
  constructor
  · intro hs j
    simpa only [named, h] using hs j
  · intro hs j
    simpa only [named, h] using hs j

def sample : Position :=
  ⟨state controlMid, (covered _ control_onB).1⟩

theorem sample_ok : sliceMatch named sample.val := (slice_equiv _).2 control_slice

abbrev Coord := Fin 369600 × Fin 239500800 × Fin 11520

def decode (x : Coord) : State :=
  join (bodyAt (fiber named sample x.1) x.2.1) (corner x.2.2)

theorem exists_index (c : Shell.Index) :
    ∃ x : Coord, decode x = state (middle c) := by
  have hl := (covered (middle c) (middle_onB c)).1
  have hp := (slice_equiv _).2 (middle_slice c)
  obtain ⟨q,e,i,hi⟩ := canonical_cover named sample sample_ok _ hl hp
  exact ⟨(q,e,i),hi⟩

def index (c : Shell.Index) : Coord := Classical.choose (exists_index c)

theorem index_spec (c : Shell.Index) : decode (index c) = state (middle c) :=
  Classical.choose_spec (exists_index c)

theorem index_injective : Function.Injective index := by
  intro c d h
  apply unique_core
  exact (index_spec c).symm.trans ((congrArg decode h).trans (index_spec d))

/-- The transported family is a genuine subset of this named slice.
All unrestricted sites are included in the decoding equality. -/
theorem indexed_bound (c : Shell.Index) :
    legal (decode (index c)) ∧ sliceMatch named (decode (index c)) ∧
      within (decode (index c)) 16 := by
  rw [index_spec]
  exact ⟨(covered _ (middle_onB c)).1, (slice_equiv _).2 (middle_slice c),
    (covered _ (middle_onB c)).2⟩

/-- A full slice still requires certificates outside this image. The bound
16 is charged as 4 entrance, 11 core, 1 exit. -/
theorem residual_at_21
    (rest : ∀ s, legal s → sliceMatch named s →
      (¬ ∃ c, decode (index c) = s) → within s 21) :
    ∀ s, legal s → sliceMatch named s → within s 21 := by
  classical
  intro s hs hp
  by_cases h : ∃ c, decode (index c) = s
  · obtain ⟨c,hc⟩ := h
    rw [← hc]
    exact weaken (indexed_bound c).2.2 (by decide)
  · exact rest s hs hp h

/-- A fixed corner at every opposite palette already gives 369,600
    distinct physical states in this slice. -/
def palettePoint (q : Fin 369600) : State := decode (q,0,0)

theorem palettePoint_valid (q : Fin 369600) :
    legal (palettePoint q) ∧ sliceMatch named (palettePoint q) :=
  canonical_join named sample sample_ok q 0 0

theorem palettePoint_injective : Function.Injective palettePoint := by
  intro q r h
  have hb : sameBase (bodyAt (fiber named sample q) 0)
      (bodyAt (fiber named sample r) 0) := by
    intro j hj
    have e := congrFun h j
    simp only [palettePoint, decode, join,
      show ¬ j.val < 24 by omega, ↓reduceIte] at e
    exact e
  exact (base_coordinates named sample q r 0 0 hb).1

/-- Varying the edge as well gives a much larger legal family, with
    no solving cost implied for its members. -/
def basePoint (z : Fin 369600 × Fin 239500800) : State :=
  decode (z.1,z.2,0)

theorem basePoint_valid (z : Fin 369600 × Fin 239500800) :
    legal (basePoint z) ∧ sliceMatch named (basePoint z) :=
  canonical_join named sample sample_ok z.1 z.2 0

theorem basePoint_injective : Function.Injective basePoint := by
  intro a b h
  have hb : sameBase (bodyAt (fiber named sample a.1) a.2)
      (bodyAt (fiber named sample b.1) b.2) := by
    intro j hj
    have e := congrFun h j
    simp only [basePoint, decode, join,
      show ¬ j.val < 24 by omega, ↓reduceIte] at e
    exact e
  obtain ⟨h₁,h₂⟩ := base_coordinates named sample a.1 b.1 a.2 b.2 hb
  exact Prod.ext h₁ h₂

private theorem fin_bound {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hn : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have h := hn.length_le_of_subset (show (List.finRange n).map f ⊆ List.finRange m from
    fun x _ => List.mem_finRange x)
  simpa only [List.length_map, List.length_finRange] using h

/-- The selected-trit family cannot itself cover the whole named slice.
    This is a cardinal obstruction to this family, not a distance lower bound. -/
theorem not_full_slice :
    ¬ (∀ s, legal s → sliceMatch named s → ∃ c, decode (index c) = s) := by
  classical
  intro all
  have exists_c (q : Fin 369600) : ∃ c, decode (index c) = palettePoint q :=
    all _ (palettePoint_valid q).1 (palettePoint_valid q).2
  let f := fun q => Classical.choose (exists_c q)
  have hf (q) : decode (index (f q)) = palettePoint q := Classical.choose_spec (exists_c q)
  have fi : Function.Injective f := by
    intro q r h
    apply palettePoint_injective
    exact (hf q).symm.trans ((congrArg (fun c => decode (index c)) h).trans (hf r))
  have bad := fin_bound f fi
  omega

/-- Add the physical selected-trit image to an existing charged portfolio.
    The same exits may now use the enlarged destination bank. -/
def tritKnown (s : State) (d : Nat) : Prop :=
  ∃ c : Shell.Index, state (middle c) = s ∧ 16 ≤ d

theorem trit_sound {s : State} {d : Nat} (h : tritKnown s d) : within s d := by
  obtain ⟨c,hc,hd⟩ := h
  rw [← hc]
  exact weaken (covered _ (middle_onB c)).2 hd

def extend {X E : Type} (P : Panel X E) : Panel X E where
  body := P.body
  known := fun x d i => P.known x d i ∨ tritKnown (join (P.body x) (corner i)) d
  sound := by
    intro x d i hl h
    exact h.elim (P.sound x d i hl) trit_sound
  valid := P.valid
  exit := P.exit
  next := P.next
  rank := P.rank
  symmetry := P.symmetry
  aligned := P.aligned

/-- A charged exit into the trit image is useful only when at least
    sixteen turns remain. This includes full physical destination alignment. -/
theorem exit_to_trit {X E : Type} (P : Panel X E) (k : Nat) (x : X)
    (i : Fin 11520) (e : E) (hv : P.valid x e i)
    (hc : (P.exit x e).length + 16 ≤ k)
    (hm : tritKnown (join (P.body (P.next x e)) (corner (P.rank x e i)))
      (k - (P.exit x e).length)) : hit (extend P) k x i e := by
  refine ⟨hv,?_,?_⟩
  · change (P.exit x e).length ≤ k
    omega
  · exact Or.inr hm

theorem aligned_extend {E : Type} (P : Panel (Fin 369600 × Fin 239500800) E)
    (ha : aligned named sample P) : aligned named sample (extend P) := ha

/-- For the literal slice, combine the old masks, the priced trit image,
    and every affordable exit to either. Only the exact new holes remain. -/
theorem extended_criterion {E : Type}
    (P : Panel (Fin 369600 × Fin 239500800) E)
    (ha : aligned named sample P) (k : Nat) :
    (∀ q e i, hole (extend P) k (q,e) i → within (decode (q,e,i)) k) ↔
      (∀ s, legal s → sliceMatch named s → within s k) :=
  canonical_criterion named sample sample_ok (extend P) (aligned_extend P ha) k

#print axioms extended_criterion
#print axioms exit_to_trit
#print axioms trit_sound
#print axioms basePoint_injective
#print axioms not_full_slice
#print axioms palettePoint_injective
#print axioms index_injective
#print axioms indexed_bound
#print axioms residual_at_21
end
end Fto.Construct23.SelectedTritPortfolio
