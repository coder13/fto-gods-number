import LongHead21Product

/-! Fixed-trit tail extension. A nonzero trit moves the edge and centre
    readings. Equal trits give the same action on those readings, so they
    can be cancelled before recovering the head parameters. -/
namespace Fto.Construct23.PricedTritTail
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.WeakSliceCore
open Fto.Construct23.IndependentPricedRuns (be a_fixed edge_stable centre_stable)
open Fto.Construct23.InterleavedProduct Fto.Construct23.LongHead21Product

set_option maxHeartbeats 2000000

private theorem be_step' : ∀ (m : Shift) f i,
    src (bmove m) (be f i) = be f (i + delta m f) := by decide +kernel
private theorem be_cover' : ∀ j : Site, Projection.edge j → ∃ f i, j = be f i := by
  decide +kernel
private theorem bd_cover' : ∀ j : Site, Projection.centre true j → ∃ f i, j = bRing f i := by
  decide +kernel

private theorem be_run' (w : List Shift) (s : State) (f : Fin 4) (i : Fin 3) :
    run s (w.map bmove) (be f i) = s (be f (i + offset (eWord w) f)) := by
  induction w generalizing s i with
  | nil => simp [eWord,offset_zero,run]
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) _ = _
    rw [ih,step,be_step',eWord,offset_shift,tri_assoc]

theorem projections (a b : List Shift) (h : eWord a = eWord b) (s : State) :
    agree Projection.edge (run s (a.map bmove)) (run s (b.map bmove)) ∧
    agree (Projection.centre true) (run s (a.map bmove)) (run s (b.map bmove)) := by
  constructor
  · intro j hj
    obtain ⟨f,i,rfl⟩ := be_cover' j hj
    rw [be_run',be_run',h]
  · intro j hj
    obtain ⟨f,i,rfl⟩ := bd_cover' j hj
    rw [WeakSliceCore.rings,WeakSliceCore.rings,h]

/-- Equal-trit tails induce one bijection on each stable projection. -/
theorem cancel_projection {D : Site → Prop} (hd : stable D)
    (a b : List Shift) (hp : ∀ s, agree D (run s (a.map bmove)) (run s (b.map bmove)))
    (s t : State) :
    agree D (run s (a.map bmove)) (run t (b.map bmove)) ↔ agree D s t := by
  constructor
  · intro h
    exact (agree_run_iff hd s t (a.map bmove)).mp (agree_trans h (agree_symm (hp t)))
  · intro h
    exact agree_trans (agree_run hd h _) (hp t)

abbrev Tail (d : Nat) (e : Edge) :=
  {c : Shell.Index // (Shell.reach c).testBit (Shell.addr d e) = true}

noncomputable def word (d : Nat) (hd : d < 12) (e : Edge) (c : Tail d e) : List Shift :=
  Classical.choose (priced d hd c.val e c.property)

theorem spec (d : Nat) (hd : d < 12) (e : Edge) (c : Tail d e) :
    (word d hd e c).length ≤ d ∧ cWord (word d hd e c) = Shell.perm c.val ∧
      eWord (word d hd e c) = e := Classical.choose_spec (priced d hd c.val e c.property)

noncomputable def tail (d : Nat) (hd : d < 12) (e : Edge) (c : Tail d e) : List Move :=
  (word d hd e c).map bmove

theorem action_inj (d : Nat) (hd : d < 12) (e : Edge) :
    Function.Injective (fun c : Tail d e => cWord (word d hd e c)) := by
  intro a b h
  apply Subtype.ext
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Shell.perm a.val) =
    Fto.Construct23.FingerprintFinite.key (Shell.perm b.val)
  change cWord (word d hd e a) = cWord (word d hd e b) at h
  rw [← (spec d hd e a).2.1, ← (spec d hd e b).2.1, h]

/-- The tail may have a nonzero trit. It must be fixed for this
    injectivity statement. Distinct trit fibres may overlap. -/
theorem product_injective (d : Nat) (hd : d < 12) (e : Edge) :
    Function.Injective (fun z : (Middle × Left) × Tail d e =>
      emit solved u v (tail d hd e) z.1.1 z.1.2 z.2) := by
  rintro ⟨⟨q,x⟩,c⟩ ⟨⟨q',x'⟩,c'⟩ eq
  let a := word d hd e c
  let b := word d hd e c'
  have hab : eWord a = eWord b := (spec d hd e c).2.2.trans (spec d hd e c').2.2.symm
  have hp (s) := projections a b hab s
  have heq : run (run (run solved (u x)) (v q)) (a.map bmove) =
      run (run (run solved (u x')) (v q')) (b.map bmove) := eq
  have pe : agree Projection.edge (run (run solved (u x)) (v q))
      (run (run solved (u x')) (v q')) := by
    apply (cancel_projection edge_stable a b (fun s => (hp s).1) _ _).1
    exact fun i _ => congrFun heq i
  have hq : q = q' := middle_sep _ _ (agree_trans
    (agree_symm (agree_run edge_stable (a_fixed _ (long_spec (cr x)).2.2 solved) (v q)))
    (agree_trans pe (agree_run edge_stable (a_fixed _ (long_spec (cr x')).2.2 solved) (v q'))))
  subst q'
  have pd : agree (Projection.centre true) (run (run solved (u x)) (v q))
      (run (run solved (u x')) (v q)) := by
    apply (cancel_projection centre_stable a b (fun s => (hp s).2) _ _).1
    exact fun i _ => congrFun heq i
  have hx : x = x' := left_sep _ _ ((agree_run_iff centre_stable _ _ (v q)).1 pd)
  subst x'
  have hc : c = c' := Fto.Construct23.PhysicalTipPairs.right_bshifts_injective _
    (legal_run (legal_run (show legal solved from ⟨[],rfl⟩) (u x)) (v q))
    (word d hd e) (action_inj d hd e) heq
  subst c'
  rfl

theorem priced_bound (d : Nat) (hd : d < 12) (e : Edge)
    (q : Middle) (x : Left) (c : Tail d e) :
    legal (emit solved u v (tail d hd e) q x c) ∧
      within (emit solved u v (tail d hd e) q x c)
        ((u x).length + (v q).length + (tail d hd e c).length) := by
  have hf : ElevenBlocks.frame 0 = solved := by
    funext i
    exact (by decide +kernel : ∀ j, ElevenBlocks.frame 0 j = solved j) i
  simpa only [hf] using InterleavedProduct.solved 0 u v (tail d hd e) q x c _ (Nat.le_refl _)

theorem bound21 (e : Edge) (q : Middle) (x : Left) (c : Tail 4 e) :
    legal (emit solved u v (tail 4 (by decide) e) q x c) ∧
      within (emit solved u v (tail 4 (by decide) e) q x c) 21 := by
  have hu : (u x).length ≤ 11 := by simpa only [u,List.length_map] using (long_spec (cr x)).1
  have hv : (v q).length ≤ 6 := (mr_spec q).1
  have hw : (tail 4 (by decide) e c).length ≤ 4 := by
    simpa only [tail,List.length_map] using (spec 4 (by decide) e c).1
  obtain ⟨hl,h⟩ := priced_bound 4 (by decide) e q x c
  exact ⟨hl, Fto.weaken h (by omega)⟩

private theorem sites_cover : ∀ j : Site, Projection.edge j ∨
    Projection.centre true j ∨ ∃ r : Fin 3, ∃ i : Tip, j = bTip r i := by
  decide +kernel

/-- Compare the projected endpoint against any representative of the
    selected trit. The final test still reads the actual labelled tips. -/
theorem match_iff (d : Nat) (hd : d < 12) (e : Edge) (c : Tail d e)
    (ref : List Shift) (hr : eWord ref = e) (s t : State) :
    run s (tail d hd e c) = t ↔
      agree Projection.edge (run s (ref.map bmove)) t ∧
      agree (Projection.centre true) (run s (ref.map bmove)) t ∧
      (∀ r i, s (bTip r (Shell.perm c.val i)) = t (bTip r i)) := by
  have hp := projections (word d hd e c) ref ((spec d hd e c).2.2.trans hr.symm) s
  have ht (r : Fin 3) (i : Tip) :
      run s (tail d hd e c) (bTip r i) = s (bTip r (Shell.perm c.val i)) := by
    exact (WeakSliceCore.tips (word d hd e c) s r i).trans
      (congrArg (fun f : Tip → Tip => s (bTip r (f i))) (spec d hd e c).2.1)
  constructor
  · intro h
    exact ⟨fun j hj => (hp.1 j hj).symm.trans (congrFun h j),
      fun j hj => (hp.2 j hj).symm.trans (congrFun h j),
      fun r i => (ht r i).symm.trans (congrFun h _)⟩
  · rintro ⟨he,hc,ht'⟩
    funext j
    rcases sites_cover j with hj | hj | ⟨r,i,rfl⟩
    · exact (hp.1 j hj).trans (he j hj)
    · exact (hp.2 j hj).trans (hc j hj)
    · exact (ht r i).trans (ht' r i)

/-- A real nonzero-trit fibre, with a concrete distinct 204-state
    subfamily. No disjointness from other trits is asserted. -/
def controlTrit : Edge := eWord [0]
def controlTail : Tail 4 controlTrit := ⟨1, by decide +kernel⟩
theorem control_nonzero : controlTrit ≠ 0 := by decide +kernel

theorem concrete_nonzero :
    ∃ f : Fin 12 × Fin 17 → State, Function.Injective f ∧
      ∀ i, legal (f i) ∧ within (f i) 21 := by
  let f := fun z : Fin 12 × Fin 17 =>
    emit solved u v (tail 4 (by decide) controlTrit)
      (control z.2) (headControl z.1) controlTail
  refine ⟨f, ?_, fun z => bound21 _ _ _ _⟩
  intro a b h
  have hh : ((control a.2,headControl a.1),controlTail) =
      ((control b.2,headControl b.1),controlTail) := product_injective 4 (by decide) _ h
  exact Prod.ext
    (headControl_injective (congrArg (fun z : (Middle × Left) × Tail 4 controlTrit => z.1.2) hh))
    (control_injective (congrArg (fun z : (Middle × Left) × Tail 4 controlTrit => z.1.1) hh))

#print axioms concrete_nonzero
#print axioms match_iff
#print axioms projections
#print axioms product_injective
#print axioms priced_bound
#print axioms bound21
end Fto.Construct23.PricedTritTail
