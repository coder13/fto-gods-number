import IndependentPricedRuns

/-! A priced three-segment family using the radius-eleven shell and all
    physically distinct edge readings of unrestricted words of length at most six. -/
namespace Fto.Construct23.LongHead21Product
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.InterleavedProduct Fto.Construct23.IndependentPricedRuns
open Fto.Construct23.WeakSliceCore

def At (d : Nat) := {c : Shell.Index // (Shell.reach c).testBit (Shell.addr d 0) = true}
noncomputable def atWord (d : Nat) (hd : d < 12) (c : At d) : List Shift :=
  Classical.choose (priced d hd c.val 0 c.property)
theorem at_spec (d : Nat) (hd : d < 12) (c : At d) : (atWord d hd c).length ≤ d ∧
    cWord (atWord d hd c) = Shell.perm c.val ∧ eWord (atWord d hd c) = 0 :=
  Classical.choose_spec (priced d hd c.val 0 c.property)
abbrev Long := At 11
abbrev Short := At 4
noncomputable def word (c : Short) := atWord 4 (by decide) c
theorem word_spec (c : Short) : (word c).length ≤ 4 ∧
    cWord (word c) = Shell.perm c.val ∧ eWord (word c) = 0 :=
  at_spec 4 (by decide) c
noncomputable def longWord (c : Long) := atWord 11 (by decide) c
theorem long_spec (c : Long) : (longWord c).length ≤ 11 ∧
    cWord (longWord c) = Shell.perm c.val ∧ eWord (longWord c) = 0 :=
  at_spec 11 (by decide) c

noncomputable def csig (c : Long) : State := fun i =>
  if Projection.centre true i then run solved ((longWord c).map move) i else 0
def Left := {s : State // ∃ c : Long, csig c = s}
noncomputable def cr (x : Left) : Long := Classical.choose x.property
theorem cr_spec (x : Left) : csig (cr x) = x.val := Classical.choose_spec x.property

noncomputable def esig (w : List Move) : State := fun i =>
  if Projection.edge i then run solved w i else 0
def Middle := {s : State // ∃ w : List Move, w.length ≤ 6 ∧ esig w = s}
noncomputable def mr (q : Middle) : List Move := Classical.choose q.property
theorem mr_spec (q : Middle) : (mr q).length ≤ 6 ∧ esig (mr q) = q.val :=
  Classical.choose_spec q.property

noncomputable def u (x : Left) := (longWord (cr x)).map move
noncomputable def v (q : Middle) := mr q
noncomputable def w (c : Short) := (word c).map bmove

/-- The short certificate's visible signature is independent of the chosen
    word realizing its shell index. -/
theorem action_inj : Function.Injective (fun c : Short => cWord (word c)) := by
  intro a b h
  apply Subtype.ext
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Shell.perm a.val) =
    Fto.Construct23.FingerprintFinite.key (Shell.perm b.val)
  rw [← (word_spec a).2.1, ← (word_spec b).2.1]
  exact congrArg Fto.Construct23.FingerprintFinite.key h

theorem left_sep (x y : Left)
    (h : agree (Projection.centre true) (run solved (u x)) (run solved (u y))) :
    x = y := by
  apply Subtype.ext
  rw [← cr_spec x, ← cr_spec y]
  funext i
  by_cases hi : Projection.centre true i
  · simpa [csig, hi, u] using h i hi
  · simp [csig, hi]

theorem middle_sep (x y : Middle)
    (h : agree Projection.edge (run solved (v x)) (run solved (v y))) :
    x = y := by
  apply Subtype.ext
  rw [← (mr_spec x).2, ← (mr_spec y).2]
  funext i
  by_cases hi : Projection.edge i
  · simpa [esig, hi, v] using h i hi
  · simp [esig, hi]

theorem family_injective :
    Function.Injective (fun z : (Middle × Left) × Short =>
      emit solved u v w z.1.1 z.1.2 z.2) := by
  apply emit_injective_checker solved (by exact ⟨[], rfl⟩)
    u v word true action_inj Projection.edge (Projection.centre true)
    edge_stable centre_stable
  · intro t x
    exact a_fixed _ (long_spec (cr x)).2.2 t
  · intro t y
    exact (b_fixed _ (word_spec y).2.2 t).1
  · intro t y
    exact (b_fixed _ (word_spec y).2.2 t).2
  · exact middle_sep
  · exact left_sep

theorem family_cost (q : Middle) (x : Left) (c : Short) :
    legal (emit solved u v w q x c) ∧ within (emit solved u v w q x c) 21 := by
  have hu : (u x).length ≤ 11 := by
    simpa only [u, List.length_map] using (long_spec (cr x)).1
  have hv : (v q).length ≤ 6 := by
    exact (mr_spec q).1
  have hw : (w c).length ≤ 4 := by
    simpa only [w, List.length_map] using (word_spec c).1
  have hf : ElevenBlocks.frame 0 = solved := by
    funext i
    exact (by decide +kernel : ∀ j, ElevenBlocks.frame 0 j = solved j) i
  simpa only [hf] using InterleavedProduct.solved 0 u v w q x c 21 (by omega)

/-- Charge the actual three selected words, so shorter arrivals retain
    their slack instead of paying the worst-case 21. -/
theorem priced_bound (q : Middle) (x : Left) (c : Short) :
    legal (emit solved u v w q x c) ∧
      within (emit solved u v w q x c) ((u x).length + (v q).length + (w c).length) := by
  have hf : ElevenBlocks.frame 0 = solved := by
    funext i
    exact (by decide +kernel : ∀ j, ElevenBlocks.frame 0 j = solved j) i
  simpa only [hf] using InterleavedProduct.solved 0 u v w q x c _ (Nat.le_refl _)

private theorem sites_cover : ∀ j : Site, Projection.edge j ∨
    Projection.centre true j ∨ ∃ r : Fin 3, ∃ i : Tip, j = bTip r i := by
  decide +kernel

/-- Physical recognition for the 11/6/4 generator. The edge test and
    centre test identify the head parameters, but the labelled B-tip test
    is required to certify the actual endpoint. -/
theorem match_iff (t : State) (q : Middle) (x : Left) (c : Short) :
    emit solved u v w q x c = t ↔
      agree Projection.edge (run solved (v q)) t ∧
      agree (Projection.centre true) (run (run solved (u x)) (v q)) t ∧
      (∀ r i, run (run solved (u x)) (v q) (bTip r (Shell.perm c.val i)) = t (bTip r i)) := by
  let s := run (run solved (u x)) (v q)
  have hf := b_fixed (word c) (word_spec c).2.2 s
  have ht (r : Fin 3) (i : Tip) :
      run s (w c) (bTip r i) = s (bTip r (Shell.perm c.val i)) := by
    exact (WeakSliceCore.tips (word c) s r i).trans
      (congrArg (fun f : Tip → Tip => s (bTip r (f i))) (word_spec c).2.1)
  have hu := a_fixed _ (long_spec (cr x)).2.2 solved
  have he := agree_run edge_stable hu (v q)
  change run s (w c) = t ↔ _
  constructor
  · intro h
    exact ⟨fun j hj => (he j hj).symm.trans ((hf.1 j hj).symm.trans (congrFun h j)),
      fun j hj => (hf.2 j hj).symm.trans (congrFun h j),
      fun r i => (ht r i).symm.trans (congrFun h _)⟩
  · rintro ⟨he',hd,hc⟩
    funext j
    rcases sites_cover j with hj | hj | ⟨r,i,rfl⟩
    · exact (hf.1 j hj).trans ((he j hj).trans (he' j hj))
    · exact (hf.2 j hj).trans (hd j hj)
    · exact (ht r i).trans (hc r i)

theorem recognized_bound (t : State)
    (h : ∃ (q : Middle) (x : Left) (c : Short),
      agree Projection.edge (run solved (v q)) t ∧
      agree (Projection.centre true) (run (run solved (u x)) (v q)) t ∧
      (∀ r i, run (run solved (u x)) (v q) (bTip r (Shell.perm c.val i)) = t (bTip r i))) :
    legal t ∧ within t 21 := by
  obtain ⟨q,x,c,hc⟩ := h
  rw [← (match_iff t q x c).2 hc]
  exact family_cost q x c

/-- An explicit finite control inside the variable middle bank. -/
def controlWord (i : Fin 17) : List Move :=
  if h : i.val < 16 then [⟨i.val,h⟩] else []

noncomputable def control (i : Fin 17) : Middle :=
  ⟨esig (controlWord i), controlWord i, by
    unfold controlWord
    split <;> simp, rfl⟩

theorem control_injective : Function.Injective control := by
  have separate : ∀ i j : Fin 17,
      (∀ p : Site, Projection.edge p →
        run solved (controlWord i) p = run solved (controlWord j) p) → i = j := by
    decide +kernel
  intro i j h
  apply separate
  intro p hp
  have hh := congrFun (congrArg Subtype.val h) p
  simpa only [control,esig,if_pos hp] using hh

/-- Seventeen distinct physical positions for every chosen head and tail.
    The full product theorem also allows all length-six middle signatures. -/
theorem control_family (x : Left) (c : Short) :
    Function.Injective (fun i => emit solved u v w (control i) x c) ∧
      ∀ i, legal (emit solved u v w (control i) x c) ∧
        within (emit solved u v w (control i) x c) 21 := by
  refine ⟨?_, fun i => family_cost _ _ _⟩
  intro i j h
  have hh : ((control i,x),c) = ((control j,x),c) := family_injective h
  exact control_injective (congrArg (fun z : (Middle × Left) × Short => z.1.1) hh)

/-- The identity shell lies in both banks, so the finite control is
    inhabited without assuming any supply theorem. -/
noncomputable def identityLeft : Left :=
  ⟨csig ⟨0, by decide +kernel⟩, ⟨⟨0, by decide +kernel⟩, rfl⟩⟩
def identityShort : Short := ⟨0, by decide +kernel⟩

/-- A twelve-element control bank distinguished by the true-side
    physical centre tips. -/
theorem csig_tip (c : Long) (i : Tip) :
    csig c (tipSite 2 i) = solved (tipSite 2 (Shell.perm c.val i)) := by
  have hi : ∀ j : Tip, Projection.centre true (tipSite 2 j) := by decide +kernel
  simp [csig, hi, Algebra.tips, (long_spec c).2.1]

noncomputable def headControl (i : Fin 12) : Left :=
  let c : Long := ⟨Fin.ofNat 11520 i.val, (by
    decide +kernel : ∀ j : Fin 12, (Shell.reach (Fin.ofNat 11520 j.val)).testBit
      (Shell.addr 11 0) = true) i⟩
  ⟨csig c, ⟨c,rfl⟩⟩

theorem headControl_injective : Function.Injective headControl := by
  intro i j h
  have hh := congrArg Subtype.val h
  have he : ∀ k : Tip, solved (tipSite 2 (Shell.perm (Fin.ofNat 11520 i.val) k)) =
      solved (tipSite 2 (Shell.perm (Fin.ofNat 11520 j.val) k)) := by
    intro k
    have hk := congrFun hh (tipSite 2 k)
    let a : Long := ⟨Fin.ofNat 11520 i.val, (by
      decide +kernel : ∀ j : Fin 12, (Shell.reach (Fin.ofNat 11520 j.val)).testBit
        (Shell.addr 11 0) = true) i⟩
    let b : Long := ⟨Fin.ofNat 11520 j.val, (by
      decide +kernel : ∀ j : Fin 12, (Shell.reach (Fin.ofNat 11520 j.val)).testBit
        (Shell.addr 11 0) = true) j⟩
    change csig a (tipSite 2 k) = csig b (tipSite 2 k) at hk
    exact (csig_tip a k).symm.trans (hk.trans (csig_tip b k))
  exact (by decide +kernel : ∀ a b : Fin 12,
    (∀ k : Tip, solved (tipSite 2 (Shell.perm (Fin.ofNat 11520 a.val) k)) =
      solved (tipSite 2 (Shell.perm (Fin.ofNat 11520 b.val) k))) → a = b) i j he

/-- A concrete 12-by-17 subfamily of the priced generator. -/
theorem concrete_product :
    ∃ f : Fin 12 × Fin 17 → State, Function.Injective f ∧
      ∀ i, legal (f i) ∧ within (f i) 21 := by
  let f := fun z : Fin 12 × Fin 17 => emit solved u v w (control z.2) (headControl z.1) identityShort
  refine ⟨f, ?_, fun z => family_cost _ _ _⟩
  intro a b h
  have hh : ((control a.2,headControl a.1),identityShort) =
      ((control b.2,headControl b.1),identityShort) := family_injective h
  exact Prod.ext (headControl_injective (congrArg (fun z : (Middle × Left) × Short => z.1.2) hh))
    (control_injective (congrArg (fun z : (Middle × Left) × Short => z.1.1) hh))

theorem concrete_control :
    ∃ f : Fin 17 → State, Function.Injective f ∧ ∀ i, legal (f i) ∧ within (f i) 21 :=
  ⟨_, (control_family identityLeft identityShort).1,
    (control_family identityLeft identityShort).2⟩

#print axioms priced_bound
#print axioms match_iff
#print axioms recognized_bound
#print axioms concrete_product
#print axioms concrete_control
#print axioms family_injective
#print axioms family_cost
end Fto.Construct23.LongHead21Product
