import B03Puncture

/-! Reduction of lost entrances to a finite ball about a physical anchor. -/
namespace Fto.Construct23.B03Predecessors
open Fto Fto.Construct23.B03Puncture
open Fto.Construct23.Guard221Symmetry

set_option maxHeartbeats 4000000

private theorem mv_surj : ∀ k : Orbit.Generator, ∀ m : Move,
    ∃ n : Move, Orbit.mv k n = m := by decide +kernel

private theorem word_lift (k : Orbit.Generator) (w : List Move) :
    ∃ v : List Move, v.length = w.length ∧ v.map (Orbit.mv k) = w := by
  induction w with
  | nil => exact ⟨[], rfl, rfl⟩
  | cons m w ih =>
    obtain ⟨n, hn⟩ := mv_surj k m
    obtain ⟨v, hv, he⟩ := ih
    exact ⟨n :: v, by simp [hv], by simp [hn, he]⟩

/-- A physical path out of a symmetry image lifts to an equally long path
    out of the original state, followed by a symmetry. -/
theorem from_run {x y : State} (h : Orbit.From (· = x) y)
    (w : List Move) :
    ∃ v : List Move, v.length = w.length ∧
      Orbit.From (· = run x v) (run y w) := by
  induction h generalizing w with
  | start he =>
    subst_vars
    exact ⟨w, rfl, .start rfl⟩
  | change k h ih =>
    obtain ⟨v, hv, he⟩ := word_lift k w
    obtain ⟨u, hu, hf⟩ := ih v
    refine ⟨u, hu.trans hv, ?_⟩
    rw [← he, ← Orbit.equiv]
    exact .change k hf

/-- Every physical predecessor of a paired image has a representative in
    the same-radius ball around the anchor. -/
theorem predecessor {x s t : State} (hx : legal x)
    (a : Symmetry.Index) (ht : Symmetry.act a x = t)
    (w : List Move) (hw : run t w = s) :
    ∃ v : List Move, v.length = w.length ∧
      ∃ b : Symmetry.Index, Symmetry.act b (run x v) = s := by
  subst t
  obtain ⟨v, hv, hf⟩ := from_run
    (Symmetry.generated (Symmetry.legal_labels hx) a) w
  refine ⟨v, hv, ?_⟩
  have hl := Symmetry.legal_labels (legal_run hx v)
  obtain ⟨b, hb⟩ := (Symmetry.orbit_iff hl).1 hf
  exact ⟨b, hb.trans hw⟩


private def six (f : α → α) (x : α) := f (f (f (f (f (f x)))))

private theorem pos_six : ∀ k i, six (Orbit.pos k) i = i := by decide +kernel
private theorem col_six : ∀ (k : Orbit.Generator) (i : Site),
    six (Orbit.col k) i.val = i.val := by decide +kernel

private theorem act_six (k : Orbit.Generator) {s : State}
    (hs : ∀ i, s i < 60) : six (Orbit.act k) s = s := by
  funext i
  change six (Orbit.col k) (s (six (Orbit.pos k) i)) = s i
  rw [pos_six]
  exact col_six k ⟨s i, hs i⟩

private theorem from_trans {x y z : State}
    (h : Orbit.From (· = x) y) (g : Orbit.From (· = y) z) :
    Orbit.From (· = x) z := by
  induction g with
  | start he => subst_vars; exact h
  | change k _ ih => exact .change k ih

private theorem gen_reverse (k : Orbit.Generator) {s : State} (hs : legal s) :
    Orbit.From (· = Orbit.act k s) s := by
  have h : Orbit.From (· = Orbit.act k s) (Orbit.act k s) := .start rfl
  have h2 := Orbit.From.change k h
  have h3 := Orbit.From.change k h2
  have h4 := Orbit.From.change k h3
  have h5 := Orbit.From.change k h4
  have h6 := Orbit.From.change k h5
  change Orbit.From (· = Orbit.act k s) (six (Orbit.act k) s) at h6
  rwa [act_six k (Symmetry.legal_labels hs)] at h6

private theorem from_reverse {x y : State} (hx : legal x)
    (h : Orbit.From (· = x) y) : legal y ∧ Orbit.From (· = y) x := by
  induction h with
  | start he => subst_vars; exact ⟨hx, .start rfl⟩
  | change k _ ih =>
    exact ⟨SymmetryLegalTransfer.generator_legal k ih.1,
      from_trans (gen_reverse k ih.1) ih.2⟩

private theorem undo_sym {s : State} (hs : legal s) (a : Symmetry.Index) :
    ∃ b : Symmetry.Index, Symmetry.act b (Symmetry.act a s) = s := by
  have h := from_reverse hs (Symmetry.generated (Symmetry.legal_labels hs) a)
  exact (Symmetry.orbit_iff (Symmetry.legal_labels h.1)).1 h.2

/-- Orbit membership of a legal state is invariant under a paired
    symmetry. In particular, a witness outside the deleted orbit can be
    checked in its cheaper representative frame. -/
theorem orbit03_act_iff {s : State} (hs : legal s) (a : Symmetry.Index) :
    orbit03 (Symmetry.act a s) ↔ orbit03 s := by
  have ha := (SymmetryLegalTransfer.paired_transfer hs a 0).1
  have forward {x y : State} (hx : legal x) (hy : legal y)
      (h : Orbit.From (· = x) y) (h' : orbit03 x) : orbit03 y := by
    obtain ⟨b, hb⟩ := h'
    have h₁ := Symmetry.generated (Symmetry.legal_labels legal03) b
    rw [hb] at h₁
    exact (Symmetry.orbit_iff (Symmetry.legal_labels legal03)).1
      (from_trans h₁ h)
  constructor
  · intro h
    obtain ⟨b, hb⟩ := undo_sym hs a
    have h' := Symmetry.generated (Symmetry.legal_labels ha) b
    rw [hb] at h'
    exact forward ha hs h' h
  · intro h
    exact forward hs ha (Symmetry.generated (Symmetry.legal_labels hs) a) h

/-- The native entrance has two free symmetries. Undo both before lifting
    its physical path, retaining the exact turn length. -/
theorem entrance_predecessor {x s t : State} (hx : legal x)
    (ho : ∃ a : Symmetry.Index, Symmetry.act a x = t)
    (hs : legal s) (he : entrance s t) :
    ∃ v : List Move, v.length ≤ 2 ∧
      ∃ b : Symmetry.Index, Symmetry.act b (run x v) = s := by
  obtain ⟨w, hw, a, b, hab⟩ := he
  have h0 := legal_run hs w
  obtain ⟨a', ha⟩ := undo_sym h0 a
  obtain ⟨b', hb⟩ := undo_sym (SymmetryLegalTransfer.paired_transfer h0 a 0).1 b
  obtain ⟨c, hc⟩ := ho
  -- Compose the three generated symmetry paths using reversibility.
  have h1 := Symmetry.generated (Symmetry.legal_labels hx) c
  rw [hc, ← hab] at h1
  have h2 := Symmetry.generated
    (Symmetry.legal_labels (SymmetryLegalTransfer.paired_transfer
        (SymmetryLegalTransfer.paired_transfer h0 a 0).1 b 0).1) b'
  rw [hb] at h2
  have h3 := Symmetry.generated
    (Symmetry.legal_labels (SymmetryLegalTransfer.paired_transfer h0 a 0).1) a'
  rw [ha] at h3
  have h4 := from_trans (from_trans h1 h2) h3
  obtain ⟨v, hv, hf⟩ := from_run h4 (ArrivalUnion.back w)
  rw [ArrivalUnion.undo] at hf
  have hl := Symmetry.legal_labels (legal_run hx v)
  obtain ⟨d, hd⟩ := (Symmetry.orbit_iff hl).1 hf
  refine ⟨v, ?_, d, hd⟩
  have hbLen := ArrivalUnion.back_length w
  omega

/-- It suffices to check the radius-two physical predecessor ball of
    B03. Each representative can have a different safe entrance or a
    direct 23-turn solution. The hypothesis is finite after enumerating
    words, and does not assume the native classification is correct. -/
theorem upper_of_ball {N : Nat} (slices : Fin N → Slice)
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected slices t)
    (solve : ∀ s, legal s → selected slices s → ¬ orbit03 s → within s 21)
    (ball : ∀ v : List Move, v.length ≤ 2 →
      within (run b03 v) 23 ∨
        ∃ t, entrance (run b03 v) t ∧ selected slices t ∧ ¬ orbit03 t) :
    upper 23 := by
  classical
  intro s hs
  obtain ⟨t, he, ht⟩ := access s hs
  by_cases ho : orbit03 t
  · obtain ⟨v, hv, b, hb⟩ := entrance_predecessor legal03 ho hs he
    have hl := legal_run legal03 v
    have h : within (run b03 v) 23 := by
      rcases ball v hv with h | ⟨u, hu, hp, hn⟩
      · exact h
      · exact safe_bound slices orbit03 solve hl hu hp hn
    rw [← hb]
    exact Symmetry.expand (Symmetry.legal_labels hl) h b
  · exact safe_bound slices orbit03 solve hs he ht ho


/-- Named native audit frame. Its site and color maps are the physical
    paired action (3,13), not an arbitrary relabelling. -/
def y03 : State := Symmetry.act (3,13) b03

theorem y03_literal : ∀ i : Site, y03 i =
    ((0x2b2b2a2a2b282925242a2827282727262425262529262924191823211c1f1b1d22201a1e030107050401030002040006010402070305060007020605 : Nat) >>> (8*i.val)) % 256 := by
  decide +kernel

theorem legal_y03 : legal y03 :=
  (SymmetryLegalTransfer.paired_transfer legal03 (3,13) 23).1

/-- The 24 literal native side-zero palettes in model.txt order. -/
def nativeSlices (j : Fin 24) : Slice :=
  ⟨false, fun i => (([
    [39,40,42,39,43,40,42,39,43,42,43,40],
    [39,40,43,39,42,40,43,39,42,43,42,40],
    [39,40,42,39,42,43,39,40,43,43,42,40],
    [39,40,43,39,43,42,39,40,42,42,43,40],
    [39,39,40,42,43,40,42,43,39,42,43,40],
    [39,39,40,43,42,40,43,42,39,43,42,40],
    [39,39,39,40,40,42,40,43,43,43,42,42],
    [39,39,39,40,40,43,40,42,42,42,43,43],
    [39,39,40,42,40,43,42,43,39,43,40,42],
    [39,39,40,43,40,42,43,42,39,42,40,43],
    [39,39,40,40,42,42,39,43,43,42,43,40],
    [39,39,40,40,43,43,39,42,42,43,42,40],
    [39,39,40,39,40,42,40,43,42,42,43,43],
    [39,39,40,39,40,43,40,42,43,43,42,42],
    [39,39,40,42,42,43,39,40,43,40,43,42],
    [39,39,40,43,43,42,39,40,42,40,42,43],
    [39,39,40,42,40,43,43,39,40,43,42,42],
    [39,39,40,43,40,42,42,39,40,42,43,43],
    [39,39,40,39,42,43,42,43,42,40,40,43],
    [39,39,40,39,43,42,43,42,43,40,40,42],
    [39,39,40,42,40,43,39,40,43,42,42,43],
    [39,39,40,43,40,42,39,40,42,43,43,42],
    [39,39,40,42,43,40,43,39,43,40,42,42],
    [39,39,40,43,42,40,42,39,42,40,43,43]] : List (List Nat)).getD j.val []).getD i.val 0⟩

theorem named_y03 : sliceMatch (nativeSlices 12) y03 := by
  unfold sliceMatch
  decide +kernel

private theorem orbit_y03 {t : State} (h : orbit03 t) :
    ∃ a : Symmetry.Index, Symmetry.act a y03 = t := by
  obtain ⟨a, ha⟩ := h
  have hy := Symmetry.generated (Symmetry.legal_labels legal03) (3,13)
  obtain ⟨inv, hi⟩ := undo_sym legal03 (3,13)
  have h1 := Symmetry.generated (Symmetry.legal_labels legal_y03) inv
  change Symmetry.act inv y03 = b03 at hi
  rw [hi] at h1
  have h2 := Symmetry.generated (Symmetry.legal_labels legal03) a
  rw [ha] at h2
  exact (Symmetry.orbit_iff (Symmetry.legal_labels legal_y03)).1
    (from_trans h1 h2)

/-- The finite check can use the native named frame directly. Each of
    its radius-two predecessors needs a safe entrance or direct solution.
    The orbit deletion and universal 21-turn premise are unchanged. -/
theorem upper_of_named_ball {N : Nat} (slices : Fin N → Slice)
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected slices t)
    (solve : ∀ s, legal s → selected slices s → ¬ orbit03 s → within s 21)
    (ball : ∀ v : List Move, v.length ≤ 2 →
      within (run y03 v) 23 ∨
        ∃ t, entrance (run y03 v) t ∧ selected slices t ∧ ¬ orbit03 t) :
    upper 23 := by
  classical
  intro s hs
  obtain ⟨t, he, ht⟩ := access s hs
  by_cases ho : orbit03 t
  · obtain ⟨v, hv, b, hb⟩ := entrance_predecessor legal_y03 (orbit_y03 ho) hs he
    have hl := legal_run legal_y03 v
    have h : within (run y03 v) 23 := by
      rcases ball v hv with h | ⟨u, hu, hp, hn⟩
      · exact h
      · exact safe_bound slices orbit03 solve hl hu hp hn
    rw [← hb]
    exact Symmetry.expand (Symmetry.legal_labels hl) h b
  · exact safe_bound slices orbit03 solve hs he ht ho

#print axioms y03_literal
#print axioms upper_of_named_ball
def bypassHead (k : Fin 6) : List Move :=
  ([[2,7],[7,8],[14,5],[0,11],[12,10],[14]] : List (List Move)).getD k.val []

/-- The six exceptional native predecessors are literal physical states. -/
theorem bypass_head_replay (k : Fin 6) :
    run y03 (bypassHead k) = bypassState k := by
  funext i
  exact (by decide +kernel : ∀ k : Fin 6, ∀ i : Site,
    run y03 (bypassHead k) i = bypassState k i) k i

/-- A finite native classification can discharge the ball obligation once
    its safe-entry rows and exceptional rows are checked in this model. -/
theorem upper_of_classification
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected nativeSlices t)
    (solve : ∀ s, legal s → selected nativeSlices s → ¬ orbit03 s → within s 21)
    (classify : ∀ v : List Move, v.length ≤ 2 →
      (∃ k : Fin 6, run y03 v = bypassState k) ∨
        ∃ t, entrance (run y03 v) t ∧ selected nativeSlices t ∧ ¬ orbit03 t) :
    upper 23 := by
  apply upper_of_named_ball nativeSlices access solve
  intro v hv
  rcases classify v hv with ⟨k,hk⟩ | h
  · left
    rw [hk]
    exact (bypass_bound k).2
  · exact Or.inr h

#print axioms upper_of_classification
#print axioms bypass_head_replay
#print axioms upper_of_ball
#print axioms from_run
#print axioms entrance_predecessor
end Fto.Construct23.B03Predecessors
