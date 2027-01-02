import SymmetricCornerFamily
import SingleBodyProbeData
namespace Fto.Construct23.SingleBodyProbe
open Fto Fto.Fibre Fto.Construct23.ExtendedCorner
open Fto.Construct23.SymmetricCornerFamily
open Fto.Construct23.WeakestMixedCorner Fto.Construct23.MixedCornerBank
open Fto.Construct23.PhysicalTipPairs Fto.Construct23.ElevenBlocks
open Fto.Construct23.ArrivalUnion Fto.Construct23.MixedCornerWords
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def fingerprint (s : State) : Nat :=
  [24,25,28,30,34,29,47].foldl (fun n i => 64*n + s (Fin.ofNat 60 i)) 0

theorem fingerprint_base {s t : State} (h : sameBase s t) :
    fingerprint s = fingerprint t := by
  have e : ∀ i : Nat, i < 60 → 24 ≤ i → s (Fin.ofNat 60 i) = t (Fin.ofNat 60 i) := by
    intro i hi hj
    apply h
    simpa only [Fin.val_ofNat, Nat.mod_eq_of_lt hi] using hj
  simp only [fingerprint, List.foldl_cons, List.foldl_nil,
    e 24 (by decide) (by decide), e 25 (by decide) (by decide),
    e 28 (by decide) (by decide), e 30 (by decide) (by decide),
    e 34 (by decide) (by decide), e 29 (by decide) (by decide),
    e 47 (by decide) (by decide)]

def addr (r : Symmetry.Rotation) (c : Symmetry.Relabeling) := 48*r.val+c.val

theorem addr_lt (r : Symmetry.Rotation) (c : Symmetry.Relabeling) :
    addr r c < codes.length := by
  have := r.isLt
  have := c.isLt
  have h : codes.length = 576 := by decide +kernel
  unfold addr
  omega

theorem codes_nodup : codes.Nodup := by decide +kernel

-- Each check evaluates 48 actions on one physical base.
private theorem check0 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (0,c) (observed 0)) = codes.getD (addr 0 c) 0 := by
  decide +kernel

private theorem check1 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (1,c) (observed 0)) = codes.getD (addr 1 c) 0 := by
  decide +kernel

private theorem check2 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (2,c) (observed 0)) = codes.getD (addr 2 c) 0 := by
  decide +kernel

private theorem check3 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (3,c) (observed 0)) = codes.getD (addr 3 c) 0 := by
  decide +kernel

private theorem check4 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (4,c) (observed 0)) = codes.getD (addr 4 c) 0 := by
  decide +kernel

private theorem check5 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (5,c) (observed 0)) = codes.getD (addr 5 c) 0 := by
  decide +kernel

private theorem check6 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (6,c) (observed 0)) = codes.getD (addr 6 c) 0 := by
  decide +kernel

private theorem check7 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (7,c) (observed 0)) = codes.getD (addr 7 c) 0 := by
  decide +kernel

private theorem check8 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (8,c) (observed 0)) = codes.getD (addr 8 c) 0 := by
  decide +kernel

private theorem check9 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (9,c) (observed 0)) = codes.getD (addr 9 c) 0 := by
  decide +kernel

private theorem check10 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (10,c) (observed 0)) = codes.getD (addr 10 c) 0 := by
  decide +kernel

private theorem check11 : ∀ c : Symmetry.Relabeling,
    fingerprint (Symmetry.act (11,c) (observed 0)) = codes.getD (addr 11 c) 0 := by
  decide +kernel

theorem link (r : Symmetry.Rotation) (c : Symmetry.Relabeling) :
    fingerprint (Symmetry.act (r,c) (base 0)) = codes.getD (addr r c) 0 := by
  rw [ExtendedCorner.base_observed]
  have hr : r.val = 0 ∨ r.val = 1 ∨ r.val = 2 ∨ r.val = 3 ∨ r.val = 4 ∨ r.val = 5 ∨ r.val = 6 ∨ r.val = 7 ∨ r.val = 8 ∨ r.val = 9 ∨ r.val = 10 ∨ r.val = 11 := by
    have := r.isLt
    omega
  rcases hr with h | h | h | h | h | h | h | h | h | h | h | h
  · have e : r = 0 := Fin.ext h
    subst r
    exact check0 c
  · have e : r = 1 := Fin.ext h
    subst r
    exact check1 c
  · have e : r = 2 := Fin.ext h
    subst r
    exact check2 c
  · have e : r = 3 := Fin.ext h
    subst r
    exact check3 c
  · have e : r = 4 := Fin.ext h
    subst r
    exact check4 c
  · have e : r = 5 := Fin.ext h
    subst r
    exact check5 c
  · have e : r = 6 := Fin.ext h
    subst r
    exact check6 c
  · have e : r = 7 := Fin.ext h
    subst r
    exact check7 c
  · have e : r = 8 := Fin.ext h
    subst r
    exact check8 c
  · have e : r = 9 := Fin.ext h
    subst r
    exact check9 c
  · have e : r = 10 := Fin.ext h
    subst r
    exact check10 c
  · have e : r = 11 := Fin.ext h
    subst r
    exact check11 c

theorem body_free (a b : Symmetry.Index)
    (h : sameBase (Symmetry.act a (base 0)) (Symmetry.act b (base 0))) : a = b := by
  rcases a with ⟨r,c⟩
  rcases b with ⟨s,d⟩
  have e := (link r c).symm.trans ((fingerprint_base h).trans (link s d))
  have ee : codes[addr r c]'(addr_lt r c) = codes[addr s d]'(addr_lt s d) := by
    rw [List.getElem_eq_getD, List.getElem_eq_getD]
    exact e
  have hh : addr r c = addr s d := (codes_nodup.getElem_inj).mp ee
  have hr : r = s := by
    apply Fin.ext
    have := c.isLt
    have := d.isLt
    unfold addr at hh
    omega
  have hc : c = d := by
    apply Fin.ext
    have := c.isLt
    have := d.isLt
    unfold addr at hh
    have := congrArg Fin.val hr
    omega
  exact Prod.ext hr hc

/-- The first endpoint, with all of its affordable corner actions and all paired
    symmetries. Unlike a raw symmetry multiplier, this uses the checked body guard. -/
theorem separated :
    Function.Injective (fun z : Index × Symmetry.Index =>
      Symmetry.act z.2 (run (base 0) (word z.1))) := by
  rintro ⟨e,a⟩ ⟨f,b⟩ eq
  have e1 : sameBase (Symmetry.act a (run (base 0) (word e)))
      (Symmetry.act a (base 0)) :=
    action_base a (base_fixed _ _ (word_fixed e))
  have e2 : sameBase (Symmetry.act b (run (base 0) (word f)))
      (Symmetry.act b (base 0)) :=
    action_base b (base_fixed _ _ (word_fixed f))
  have h : sameBase (Symmetry.act a (base 0)) (Symmetry.act b (base 0)) :=
    fun p hp => (e1 p hp).symm.trans ((congrFun eq p).trans (e2 p hp))
  have ab := body_free a b h
  subst b
  have hs := legal_run (base_legal 0) (word e)
  have ht := legal_run (base_legal 0) (word f)
  have eq' := Fto.Construct23.SymmetryInverse.act_injective a _ _
    (Symmetry.legal_labels hs) (Symmetry.legal_labels ht) eq
  have ef := right_from_solved (base 0) (base_legal 0) word word_separate eq'
  subst f
  rfl

/-- Any duplicate-free list of priced actions at this endpoint transports
    to equally many distinct legal states at the same cost. -/
theorem family (zs : List (Index × Symmetry.Index)) (hn : zs.Nodup)
    (cost : ∀ z ∈ zs, (row 0).1.2.length + (word z.1).length ≤ 23) :
    ((zs.map (fun z => Symmetry.act z.2 (run (base 0) (word z.1)))).Nodup ∧
      (zs.map (fun z => Symmetry.act z.2 (run (base 0) (word z.1)))).length = zs.length) ∧
      ∀ s ∈ zs.map (fun z => Symmetry.act z.2 (run (base 0) (word z.1))),
        legal s ∧ within s 23 := by
  refine ⟨⟨Fto.Construct23.GuardCoreOrbit.distinct_images _ _ hn separated,
    by simp⟩, ?_⟩
  intro s hs
  obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hs
  have hw := weaken (covered (base_within 0) (word z.1))
    (show (word z.1).length + (row 0).1.2.length ≤ 23 by
      have := cost z hz
      omega)
  exact transport (legal_run (base_legal 0) _) hw _


def actions : List Symmetry.Index := (List.finRange 12).flatMap
  (fun r => (List.finRange 48).map (fun c => (r,c)))

theorem actions_nodup : actions.Nodup := by
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_flatMap.mpr
  refine ⟨?_, ?_⟩
  · intro r _
    apply List.nodup_iff_pairwise_ne.mp
    apply List.nodup_iff_pairwise_ne.mpr
    apply List.pairwise_map.mpr
    exact (List.nodup_iff_pairwise_ne.mp (List.nodup_finRange 48)).imp
      (fun ne eq => ne (congrArg Prod.snd eq))
  · apply (List.nodup_iff_pairwise_ne.mp (List.nodup_finRange 12)).imp
    intro r s ne x hx y hy eq
    obtain ⟨c,_,hc⟩ := List.mem_map.mp hx
    obtain ⟨d,_,hd⟩ := List.mem_map.mp hy
    exact ne ((congrArg Prod.fst hc).trans
      ((congrArg Prod.fst eq).trans (congrArg Prod.fst hd).symm))

def priced : List (Index × Symmetry.Index) :=
  (selected 0).flatMap (fun e => actions.map (fun a => (e,a)))

private theorem nodup_of_mapped {α β : Type} (f : α → β) (xs : List α)
    (h : (xs.map f).Nodup) : xs.Nodup := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    apply List.nodup_cons.mpr
    refine ⟨?_, ih (List.nodup_cons.mp h).2⟩
    intro ha
    exact (List.nodup_cons.mp h).1 (List.mem_map.mpr ⟨a,ha,rfl⟩)

private theorem selected_nodup : (selected 0).Nodup := by
  exact nodup_of_mapped (fun e => ((0 : Fin 29),e)) (selected 0) (local_nodup 0)


theorem priced_nodup : priced.Nodup := by
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_flatMap.mpr
  refine ⟨?_, ?_⟩
  · intro e _
    apply List.pairwise_map.mpr
    exact (List.nodup_iff_pairwise_ne.mp actions_nodup).imp
      (fun ne eq => ne (congrArg Prod.snd eq))
  · apply (List.nodup_iff_pairwise_ne.mp selected_nodup).imp
    intro e f ne x hx y hy eq
    obtain ⟨a,_,ha⟩ := List.mem_map.mp hx
    obtain ⟨b,_,hb⟩ := List.mem_map.mp hy
    exact ne ((congrArg Prod.fst ha).trans
      ((congrArg Prod.fst eq).trans (congrArg Prod.fst hb).symm))

theorem priced_cost : ∀ z ∈ priced,
    (row 0).1.2.length + (word z.1).length ≤ 23 := by
  intro z hz
  obtain ⟨e,he,ha⟩ := List.mem_flatMap.mp hz
  obtain ⟨a,_,rfl⟩ := List.mem_map.mp ha
  have h := (List.mem_filter.mp he).2
  simpa only [Nat.add_comm] using (of_decide_eq_true h)

theorem priced_length : priced.length = 116928 := by decide +kernel

theorem concrete :
    ((priced.map (fun z => Symmetry.act z.2 (run (base 0) (word z.1)))).Nodup ∧
      (priced.map (fun z => Symmetry.act z.2 (run (base 0) (word z.1)))).length = 116928) ∧
      ∀ s ∈ priced.map (fun z => Symmetry.act z.2 (run (base 0) (word z.1))),
        legal s ∧ within s 23 := by
  obtain ⟨⟨hn,hl⟩,hw⟩ := family priced priced_nodup priced_cost
  exact ⟨⟨hn,hl.trans priced_length⟩,hw⟩

#print axioms concrete
#print axioms separated
#print axioms family

#print axioms body_free
end Fto.Construct23.SingleBodyProbe
