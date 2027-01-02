import GuardSliceFiber
import TraceCapacity

/-! Physical inventory for every realizable named side slice. -/
namespace Fto.Construct23.AllSlicesCapacity
open Fto Fto.Lower.LegalCoordinates
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardSliceFiber
open Fto.Construct23.GuardSideCodec
open Fto.Construct23.CenterFiberGeneral Fto.Construct23.CenterFixedFiber
open Fto.Construct23.TraceCapacity

private theorem map_nodup {α β : Type} {f : α → β} (inj : Function.Injective f)
    (xs : List α) (h : xs.Nodup) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    obtain ⟨ha,hxs⟩ := List.nodup_cons.mp h
    apply List.nodup_cons.mpr
    refine ⟨?_, ih hxs⟩
    intro hm
    obtain ⟨b,hb,he⟩ := List.mem_map.mp hm
    exact ha (inj he ▸ hb)

private def pairs {α β : Type} : List α → List β → List (α × β)
  | [], _ => []
  | a :: xs, ys => ys.map (fun b => (a,b)) ++ pairs xs ys

private theorem mem_pairs {α β : Type} (xs : List α) (ys : List β) (a : α) (b : β) :
    (a,b) ∈ pairs xs ys → a ∈ xs ∧ b ∈ ys := by
  induction xs with
  | nil => simp [pairs]
  | cons x xs ih =>
    intro h
    rcases List.mem_append.mp h with h | h
    · obtain ⟨v,hv,he⟩ := List.mem_map.mp h
      cases he
      exact ⟨by simp,hv⟩
    · obtain ⟨ha,hb⟩ := ih h
      exact ⟨List.mem_cons_of_mem _ ha,hb⟩

private theorem pairs_nodup {α β : Type} (xs : List α) (ys : List β)
    (hx : xs.Nodup) (hy : ys.Nodup) : (pairs xs ys).Nodup := by
  induction xs with
  | nil => simp [pairs]
  | cons x xs ih =>
    obtain ⟨hn,hs⟩ := List.nodup_cons.mp hx
    apply List.nodup_append.mpr
    refine ⟨map_nodup (fun _ _ h => congrArg Prod.snd h) _ hy, ih hs, ?_⟩
    intro a ha b hb eq
    obtain ⟨v,_,hv⟩ := List.mem_map.mp ha
    subst b
    rw [← hv] at hb
    exact hn (mem_pairs xs ys x v hb).1

private theorem pairs_length {α β : Type} (xs : List α) (ys : List β) :
    (pairs xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [pairs]
  | cons x xs ih =>
    simp only [pairs, List.length_append, List.length_map, ih, List.length_cons,
      Nat.succ_mul]
    omega

noncomputable section

private def point (t : Position) (i : Index) : Position :=
  ((Classical.choose (exact_fiber t)) i).val

private theorem point_center (t : Position) (i : Index) :
    centers (point t i).val t.val :=
  ((Classical.choose (exact_fiber t)) i).property

private theorem point_injective (t : Position) : Function.Injective (point t) := by
  intro i j h
  apply (Classical.choose_spec (exact_fiber t)).1
  exact Subtype.ext h

private def source (p : Slice) (t : Position) (q : Fin 369600) : Position :=
  representative (pack p.side (sideRank t p.side) q)

private def entry (p : Slice) (t : Position) (x : Fin 369600 × Index) : State :=
  (point (source p t x.1) x.2).val

private theorem entry_legal (p : Slice) (t : Position) (x : Fin 369600 × Index) :
    legal (entry p t x) := (point (source p t x.1) x.2).property

private theorem entry_rank (p : Slice) (t : Position) (x : Fin 369600 × Index) :
    pairRank (point (source p t x.1) x.2) =
      pack p.side (sideRank t p.side) x.1 := by
  exact ((pairRank_eq _ _).mpr (point_center _ _)).trans (representative_rank _)

private theorem entry_slice (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (x : Fin 369600 × Index) : sliceMatch p (entry p t x) := by
  apply slice_of_rank p (point (source p t x.1) x.2) t _ ht
  have hr := congrArg (fun k : PairKey => if p.side then k.1 else k.2) (entry_rank p t x)
  cases e : p.side <;> simpa [sideRank, pairRank, pack, e] using hr

private theorem entry_injective (p : Slice) (t : Position) :
    Function.Injective (entry p t) := by
  intro x y h
  have hp : point (source p t x.1) x.2 = point (source p t y.1) y.2 :=
    Subtype.ext h
  have hr := congrArg pairRank hp
  rw [entry_rank, entry_rank] at hr
  have hq : x.1 = y.1 := by
    have := congrArg (opposite p.side) hr
    cases e : p.side <;> simpa [pack, opposite, e] using this
  cases x with
  | mk a i =>
    cases y with
    | mk b j =>
      change a = b at hq
      subst b
      exact congrArg (Prod.mk a) (point_injective _ hp)

private def indices : List (Fin 369600 × Index) :=
  pairs (List.finRange 369600) (pairs (List.finRange 239500800) (List.finRange 11520))

private theorem indices_nodup : indices.Nodup :=
  pairs_nodup _ _ (List.nodup_finRange _) (pairs_nodup _ _ (List.nodup_finRange _) (List.nodup_finRange _))

private theorem indices_length : indices.length = 1019744590233600000 := by
  simp only [indices, pairs_length, List.length_finRange]

/-- No concrete giant list is evaluated. This constructs a distinct
    physical inventory of exactly the size required by the capacity test. -/
theorem inventory (p : Slice) (t : Position) (ht : sliceMatch p t.val) :
    ∃ xs : List State, xs.Nodup ∧ xs.length = 1019744590233600000 ∧
      ∀ s ∈ xs, legal s ∧ sliceMatch p s := by
  refine ⟨indices.map (entry p t), map_nodup (entry_injective p t) _ indices_nodup,
    by rw [List.length_map, indices_length], ?_⟩
  intro s hs
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp hs
  exact ⟨entry_legal p t x, entry_slice p t ht x⟩

/-- A projected word-count upper bound below the legal inventory
    precludes a uniform solution on the whole named slice. -/
theorem obstruction (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (d cap : Nat)
    (count : (endpoints physicalFrames (traceWords d) (sliceMatch p)).length ≤ cap)
    (small : cap < 1019744590233600000) :
    ¬ (∀ s, legal s → sliceMatch p s → within s d) := by
  obtain ⟨xs,hn,hl,hi⟩ := inventory p t ht
  exact not_uniform _ xs d cap hn hi count (by omega)

/-- Canonical physical representative of a named side palette. -/
def canonical (b : Bool) (q : Fin 369600) : Slice :=
  ⟨b, fun i => (representative (pack b q 0)).val (slot b i)⟩

theorem canonical_at (b : Bool) (q : Fin 369600) :
    sliceMatch (canonical b q) (representative (pack b q 0)).val :=
  fun _ => rfl

theorem canonical_rank (b : Bool) (q : Fin 369600) :
    sideRank (representative (pack b q 0)) b = q := by
  rw [sideRank_rep]
  cases b <;> rfl

/-- The physical palette rank identifies a realizable named slice,
    independently of the opposite side and all base pieces. -/
theorem canonical_iff (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (s : Position) :
    sliceMatch p s.val ↔ sliceMatch (canonical p.side (sideRank t p.side)) s.val := by
  let q := sideRank t p.side
  let u := representative (pack p.side q 0)
  have hu : sliceMatch (canonical p.side q) u.val := canonical_at _ _
  have hr : sideRank u p.side = sideRank t p.side := canonical_rank _ _
  constructor
  · intro hs
    have h := slice_rank_eq p s t hs ht
    apply slice_of_rank (canonical p.side q) s u _ hu
    exact h.trans hr.symm
  · intro hs
    have h := slice_rank_eq (canonical p.side q) s u hs hu
    exact slice_of_rank p s t (h.trans hr) ht

/-- It suffices to check the projected count on the two lists of 369,600
    canonical named palettes. The numerical DP bound is an explicit premise. -/
theorem all_named_obstruction
    (count : ∀ b q, (endpoints physicalFrames (traceWords 20)
      (sliceMatch (canonical b q))).length ≤ 799523861760354969) :
    ∀ p : Slice, ∀ t : Position, sliceMatch p t.val →
      ¬ (∀ s, legal s → sliceMatch p s → within s 20) := by
  intro p t ht solve
  let b := p.side
  let q := sideRank t b
  let u := representative (pack b q 0)
  have no := obstruction (canonical b q) u (canonical_at b q) 20
    799523861760354969 (count b q) (by decide)
  apply no
  intro s hs hc
  have hp : sliceMatch p s :=
    (canonical_iff p t ht ⟨s,hs⟩).mpr hc
  exact solve s hs hp

noncomputable def unreached (xs : List State) (d : Nat) : List State := by
  classical
  exact xs.filter (fun s => !(decide (within s d)))

/-- Counting collisions conservatively still gives a lower bound on the
    number of distinct inventory states outside the radius. -/
theorem missed_at_least (p : State → Prop) (xs : List State) (d cap : Nat)
    (distinct : xs.Nodup) (inventory : ∀ s ∈ xs, p s)
    (count : (endpoints physicalFrames (traceWords d) p).length ≤ cap) :
    xs.length - cap ≤ (unreached xs d).length := by
  classical
  let good := xs.filter (fun s => decide (within s d))
  let bad := xs.filter (fun s => !(decide (within s d)))
  have ng : good.Nodup := List.Nodup.sublist List.filter_sublist distinct
  have pg : ∀ s ∈ good, p s := by
    intro s hs
    exact inventory s (List.mem_filter.mp hs).1
  have sg : ∀ s ∈ good, within s d := by
    intro s hs
    exact of_decide_eq_true (List.mem_filter.mp hs).2
  have bound := inventory_le physicalFrames (traceWords d) p good d
    goals_complete (traceWords_complete d) ng pg sg
  have split : good.length + bad.length = xs.length := by
    simpa only [good, bad, List.length_append] using
      (List.filter_append_perm (fun s => decide (within s d)) xs).length_eq
  change xs.length - cap ≤ bad.length
  omega

/-- Conditional numerical shortfall for any full named-slice inventory. -/
theorem named_missed (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (count : (endpoints physicalFrames (traceWords 20) (sliceMatch p)).length ≤
      799523861760354969) :
    ∃ xs : List State, xs.Nodup ∧ (∀ s ∈ xs, legal s ∧ sliceMatch p s) ∧
      220220728473245031 ≤ (unreached xs 20).length := by
  classical
  obtain ⟨xs,hn,hl,hi⟩ := inventory p t ht
  refine ⟨xs,hn,hi,?_⟩
  have h := missed_at_least (sliceMatch p) xs 20 799523861760354969 hn
    (fun s hs => (hi s hs).2) count
  omega

theorem all_side_deficit :
    799523861760354969 + 220220728473245031 = 1019744590233600000 := by
  decide +kernel

#print axioms missed_at_least
#print axioms named_missed
#print axioms canonical_iff
#print axioms all_named_obstruction
#print axioms all_side_deficit
#print axioms inventory
#print axioms obstruction
end
end Fto.Construct23.AllSlicesCapacity
