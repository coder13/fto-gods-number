import GuardSliceFiber
import FixedBodyPortfolio

/-! A named-side certificate reduces to a portfolio over opposite palettes
and edge rows. Repainting constructs representatives without a move bound.
Only the charged portfolio and its residuals certify distances. -/
namespace Fto.Construct23.NamedSlicePortfolio
open Fto Fto.Fibre Fto.Lower Fto.Lower.LegalCoordinates
open Fto.Lower.LegalCentrePalettes
open Fto.Construct23.CenterFiberGeneral Fto.Construct23.GuardSliceFiber
open Fto.Construct23.Guard221Symmetry Fto.Construct23.FixedBodyPortfolio

noncomputable section
set_option maxHeartbeats 0
set_option maxRecDepth 100000

private def origin : Position := ⟨solved,⟨[],rfl⟩⟩

private def edges : Fin 239500800 → Position :=
  Classical.choose (EdgeLadder.stage0 origin)

private theorem edges_inj : Function.Injective (fun i => LegalEdges.row (edges i).val) :=
  (Classical.choose_spec (EdgeLadder.stage0 origin)).1

private theorem edges_onto (s : Position) :
    ∃ e, LegalEdges.row (edges e).val = LegalEdges.row s.val := by
  let rank := fun i => EdgeLadder.number (edges i)
  have ri : Function.Injective rank := fun _ _ h => edges_inj (EdgeLadder.equalRow h)
  obtain ⟨e,he⟩ := CornerLadder.onto rank ri (EdgeLadder.number s)
  exact ⟨e, EdgeLadder.equalRow he⟩

/-- Repaint a legal edge representative to the requested pair of palettes.
The operation has no charged path or distance claim. -/
def bodyAt (t : Position) (e : Fin 239500800) : State :=
  (Classical.choose (ExitMenu.Palettes.realize (edges e)
    (paletteRank t.val t.property false, paletteRank t.val t.property true))).val

private theorem body_base (t : Position) (e : Fin 239500800) :
    ∀ i : Site, i.val < 36 → bodyAt t e i = (edges e).val i :=
  (Classical.choose_spec (ExitMenu.Palettes.realize (edges e)
    (paletteRank t.val t.property false, paletteRank t.val t.property true))).1

private theorem body_centers (t : Position) (e : Fin 239500800) :
    centers (bodyAt t e) t.val := by
  let r := ExitMenu.Palettes.realize (edges e)
    (paletteRank t.val t.property false, paletteRank t.val t.property true)
  have h := (Classical.choose_spec r).2
  have ha : paletteRank (Classical.choose r).val (Classical.choose r).property false =
      paletteRank t.val t.property false := congrArg Prod.fst h
  have hb : paletteRank (Classical.choose r).val (Classical.choose r).property true =
      paletteRank t.val t.property true := congrArg (fun k => k.2.1) h
  exact (pairRank_eq (Classical.choose r) t).1 (Prod.ext ha hb)

/-- Every corner rank can be realized on this base. This is a legality
statement, not a short correction. -/
theorem join_legal (t : Position) (e : Fin 239500800) (i : Fin 11520) :
    legal (join (bodyAt t e) (corner i)) := by
  let u := Classical.choose (ExitMenu.Palettes.realize (edges e)
    (paletteRank t.val t.property false, paletteRank t.val t.property true))
  have hu : u.val = bodyAt t e := rfl
  obtain ⟨v,hv,hc⟩ := CornerLadder.everyCorner u i
  have hb : sameBase v.val (bodyAt t e) := by simpa only [← hu] using hv
  have hj : sameCorners v.val (corner i) := by
    intro j hj
    have h := cornerRank_spec v.val v.property j hj
    rw [hc] at h
    exact h
  have he := FixedBodyCriterion.reconstruct hb hj
  rw [← he]
  exact v.property

/-- Every legal state in a center fiber has the same physical base as
some representative in the edge catalogue. -/
theorem bodyAt_covers (t s : Position) (hc : centers s.val t.val) :
    ∃ e, sameBase s.val (bodyAt t e) := by
  obtain ⟨e,he⟩ := edges_onto s
  refine ⟨e,?_⟩
  intro i hi
  by_cases h : i.val < 36
  · let j : Fin 12 := ⟨i.val-24,by omega⟩
    have hj : LegalEdges.site j = i := by
      apply Fin.ext
      dsimp [LegalEdges.site,j]
      omega
    have row : (edges e).val i = s.val i := by
      simpa only [LegalEdges.row, hj] using congrFun he j
    exact row.symm.trans (body_base t e i h).symm
  · exact (hc i (by omega)).trans (body_centers t e i (by omega)).symm

def fiber (p : Slice) (t : Position) (q : Fin 369600) : Position :=
  representative (pack p.side (sideRank t p.side) q)

theorem fiber_slice (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (q : Fin 369600) : sliceMatch p (fiber p t q).val := by
  apply slice_of_rank p _ t _ ht
  unfold fiber
  rw [sideRank_rep]
  cases p.side <;> rfl

/-- All canonical joins are legal and retain the selected side. Thus even
when a panel omits a rank from every route it remains a real obligation. -/
theorem canonical_join (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (q : Fin 369600) (e : Fin 239500800) (i : Fin 11520) :
    legal (join (bodyAt (fiber p t q) e) (corner i)) ∧
      sliceMatch p (join (bodyAt (fiber p t q) e) (corner i)) := by
  refine ⟨join_legal _ _ _, ?_⟩
  have inside : ∀ b j, 36 ≤ (GuardSideCodec.slot b j).val := by decide +kernel
  intro j
  have hj := inside p.side j
  simp only [join, show ¬ (GuardSideCodec.slot p.side j).val < 24 by omega, ↓reduceIte]
  exact (body_centers _ _ _ hj).trans (fiber_slice p t ht q j)

/-- Different palette/edge coordinates cannot denote the same physical
base. No assumption about free symmetry actions is used. -/
theorem base_coordinates (p : Slice) (t : Position)
    (q r : Fin 369600) (e f : Fin 239500800)
    (h : sameBase (bodyAt (fiber p t q) e) (bodyAt (fiber p t r) f)) :
    q = r ∧ e = f := by
  have hc : centers (fiber p t q).val (fiber p t r).val := by
    intro j hj
    exact (body_centers _ e j hj).symm.trans
      ((h j (by omega)).trans (body_centers _ f j hj))
  have hr := (pairRank_eq (fiber p t q) (fiber p t r)).2 hc
  have hp : pack p.side (sideRank t p.side) q =
      pack p.side (sideRank t p.side) r := by
    simpa only [fiber, representative_rank] using hr
  have hq : q = r := by
    cases hb : p.side with
    | false => simpa only [hb, pack, Bool.false_eq_true, ↓reduceIte] using congrArg Prod.fst hp
    | true => simpa only [hb, pack, ↓reduceIte] using congrArg Prod.snd hp
  refine ⟨hq, edges_inj ?_⟩
  funext j
  have hj : (LegalEdges.site j).val < 36 := by
    unfold LegalEdges.site
    simp
    omega
  have hj' : 24 ≤ (LegalEdges.site j).val := by
    unfold LegalEdges.site
    simp
  exact (body_base _ e _ hj).symm.trans
    ((h _ hj').trans (body_base _ f _ hj))

/-- The chosen physical representatives must match the panel's bases.
This is a finite alignment obligation for a concrete panel. -/
def aligned {E : Type} (p : Slice) (t : Position)
    (P : Panel (Fin 369600 × Fin 239500800) E) : Prop :=
  ∀ q e, sameBase (bodyAt (fiber p t q) e) (P.body (q,e))

private theorem sideRank_pair (u : Position) (b : Bool) :
    sideRank u b = (if b then (pairRank u).1 else (pairRank u).2) := by
  cases b <;> rfl

/-- Every legal state in the named slice has an exact canonical join.
This is a physical statement, including all unrestricted pieces. -/
theorem canonical_cover (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (s : State) (hs : legal s) (hp : sliceMatch p s) :
    ∃ q e i, join (bodyAt (fiber p t q) e) (corner i) = s := by
  let u : Position := ⟨s,hs⟩
  let k := pairRank u
  let q := opposite p.side k
  have hr := slice_rank_eq p u t hp ht
  have hr' : (if p.side then k.1 else k.2) = sideRank t p.side :=
    (sideRank_pair u p.side).symm.trans hr
  have hk : pack p.side (sideRank t p.side) q = k := by
    rw [← hr']
    exact pack_eta _ _
  have hc : centers s (fiber p t q).val := by
    apply (pairRank_eq u _).1
    change k = pairRank (representative (pack p.side (sideRank t p.side) q))
    rw [hk, representative_rank]
  obtain ⟨e,he⟩ := bodyAt_covers (fiber p t q) u hc
  obtain ⟨i,hi⟩ := Lower.LegalCornerIndex.legal_index hs
  exact ⟨q,e,i,(FixedBodyCriterion.reconstruct he hi).symm⟩

theorem represents {E : Type} (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (P : Panel (Fin 369600 × Fin 239500800) E) (ha : aligned p t P)
    (s : State) (hs : legal s) (hp : sliceMatch p s) :
    ∃ x, sameBase s (P.body x) := by
  obtain ⟨q,e,i,he⟩ := canonical_cover p t ht s hs hp
  refine ⟨(q,e),?_⟩
  intro j hj
  have h := congrFun he j
  simp only [join, show ¬ j.val < 24 by omega, ↓reduceIte] at h
  exact h.symm.trans (ha q e j hj)

/-- Existing masks and all affordable exits can overlap. The residual
is their exact complement on legal joins in the selected slice. -/
def hole {X E : Type} (P : Panel X E) (k : Nat) (x : X) (i : Fin 11520) : Prop :=
  ¬ P.known x k i ∧ missing P k x i

theorem slice_criterion {X E : Type} (P : Panel X E) (p : Slice) (k : Nat)
    (represent : ∀ s, legal s → sliceMatch p s → ∃ x, sameBase s (P.body x)) :
    (∀ x i, legal (join (P.body x) (corner i)) →
      sliceMatch p (join (P.body x) (corner i)) → hole P k x i →
      within (join (P.body x) (corner i)) k) ↔
    (∀ s, legal s → sliceMatch p s → within s k) := by
  classical
  constructor
  · intro rest s hs hp
    obtain ⟨x,hx⟩ := represent s hs hp
    obtain ⟨i,hi⟩ := Lower.LegalCornerIndex.legal_index hs
    have eq := FixedBodyCriterion.reconstruct hx hi
    rw [eq] at hs hp ⊢
    by_cases h : P.known x k i
    · exact P.sound x k i hs h
    by_cases m : missing P k x i
    · exact rest x i hs hp ⟨h,m⟩
    obtain ⟨e,he⟩ := Classical.byContradiction
      (show ¬¬ ∃ e, hit P k x i e from fun hn => m ((exact_missing P k x i).mpr hn))
    exact hit_sound P hs he
  · intro all x i hs hp _
    exact all _ hs hp

/-- A finite sufficient condition for the entire named slice. The alignment
and hole certificates remain explicit premises. -/
theorem named_criterion {E : Type} (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (P : Panel (Fin 369600 × Fin 239500800) E) (ha : aligned p t P) (k : Nat) :
    (∀ x i, legal (join (P.body x) (corner i)) →
      sliceMatch p (join (P.body x) (corner i)) → hole P k x i →
      within (join (P.body x) (corner i)) k) ↔
    (∀ s, legal s → sliceMatch p s → within s k) :=
  slice_criterion P p k (represents p t ht P ha)

private theorem join_of_sameBase {a b : State} (h : sameBase a b)
    (i : Fin 11520) : join a (corner i) = join b (corner i) := by
  funext j
  unfold join
  split
  · rfl
  · rename_i hj
    exact h j (by omega)

/-- Exact residual test in canonical coordinates. The indexed candidates
are all legal, and every legal state in the named slice is represented.
A hole indicates a missing certificate, not a distance lower bound. -/
theorem canonical_criterion {E : Type} (p : Slice) (t : Position)
    (ht : sliceMatch p t.val)
    (P : Panel (Fin 369600 × Fin 239500800) E) (ha : aligned p t P) (k : Nat) :
    (∀ q e i, hole P k (q,e) i →
      within (join (bodyAt (fiber p t q) e) (corner i)) k) ↔
    (∀ s, legal s → sliceMatch p s → within s k) := by
  constructor
  · intro rest
    apply (named_criterion p t ht P ha k).1
    rintro ⟨q,e⟩ i hl hp hh
    rw [← join_of_sameBase (ha q e) i]
    exact rest q e i hh
  · intro all q e i _
    obtain ⟨hl,hp⟩ := canonical_join p t ht q e i
    exact all _ hl hp

/-- Each supplied named portfolio must solve its entire slice in 21.
The separate two-turn access premise pays the remaining turns. -/
theorem upper_of_portfolios {N : Nat} {E : Type}
    (slices : Fin N → Slice) (sample : Fin N → Position)
    (sample_ok : ∀ j, sliceMatch (slices j) (sample j).val)
    (panels : Fin N → Panel (Fin 369600 × Fin 239500800) E)
    (align : ∀ j, aligned (slices j) (sample j) (panels j))
    (rest : ∀ j q e i, hole (panels j) 21 (q,e) i →
      within (join (bodyAt (fiber (slices j) (sample j) q) e) (corner i)) 21)
    (access : ∀ s, legal s → ∃ w : List Move, w.length ≤ 2 ∧
      ∃ a b : Symmetry.Index, ∃ j : Fin N,
        sliceMatch (slices j) (Symmetry.act b (Symmetry.act a (run s w)))) :
    upper 23 := by
  apply upper_of_transported_slices slices _ access
  intro j
  exact (canonical_criterion _ _ (sample_ok j) _ (align j) 21).1 (rest j)

#print axioms canonical_cover
#print axioms canonical_criterion
#print axioms upper_of_portfolios
#print axioms base_coordinates
#print axioms join_legal
#print axioms canonical_join
#print axioms bodyAt_covers
#print axioms represents
#print axioms slice_criterion
#print axioms named_criterion
end
end Fto.Construct23.NamedSlicePortfolio
