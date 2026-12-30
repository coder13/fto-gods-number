import Fto.Uniform

namespace Fto.Physical.Refinement
open Algebra Uniform Coverage KeyBatch

abbrev Gather := Tip → Tip
abbrev Lift := Fin 81
abbrev Start := Colours → Gather → Lift → State

/-- Reconstruct the original colours and inverse corner, using the same
rotation on every route. -/
def input (p : Plan) (k : Perm) (a : Action) (z : Colours) : Colours :=
  a.col ∘ z ∘ k.val ∘ p.first.inv

def inverseCorner (k : Perm) (a : Action) : Gather := k.inv ∘ a.pos.val

theorem unfoldRoute (p : Plan) (k : Perm) (a : Action) (z : Colours) (d : Gather) :
    a.apply (z ∘ relative p k d) = input p k a z ∘ d ∘ inverseCorner k a := rfl

private theorem survives (ds : List Gather) (keep : Gather → Colours → Bool)
    {z : Colours} (pass : ∀ d ∈ ds, keep d z = true)
    {live : List Colours} (start : z ∈ live) :
    z ∈ ds.foldl (fun ys d => ys.filter (keep d)) live := by
  induction ds generalizing live with
  | nil => exact start
  | cons d ds ih =>
    exact ih (fun q hq => pass q (List.mem_cons_of_mem _ hq))
      (List.mem_filter.mpr ⟨start,pass d List.mem_cons_self⟩)

/-- Every spatial pair either admits one uniform route or is represented
by a fixed survivor and one of its twelve orientations. -/
theorem splitPair (t : Table) (p : Plan) (x : Colours) (c : Fin 11520) :
    (∃ d ∈ p.routes, x ∘ d ∘ t.cornerInv c ∉ t.failures) ∨
    ∃ j z, z ∈ sieve t p j ∧ ∃ r,
      x = input p (t.fixed j) (t.rotation r) z ∧
      t.cornerInv c = inverseCorner (t.fixed j) (t.rotation r) := by
  apply Classical.or_iff_not_imp_left.mpr
  intro none
  obtain ⟨j,r,hc⟩ := t.span c
  let a := t.rotation r
  let k := t.fixed j
  let z := a.uncol ∘ x ∘ p.first.val ∘ k.inv
  have recover : x = input p k a z := by
    funext i
    simp only [input,z,Function.comp_apply,k.reverse,p.first.cancel,a.restore]
  have bad (d) (hd : d ∈ p.routes) : z ∘ relative p k d ∈ t.failures := by
    apply a.reflect t.unique (t.closed r)
    rw [unfoldRoute,← recover]
    have mem : x ∘ d ∘ t.cornerInv c ∈ t.failures :=
      Classical.byContradiction (fun miss => none ⟨d,hd,miss⟩)
    rw [hc] at mem
    exact mem
  have start := bad _ List.mem_cons_self
  have eq : z ∘ relative p k p.first.val = z := by
    funext i
    simp only [relative,Function.comp_apply,p.first.reverse,k.cancel]
  rw [eq] at start
  refine ⟨j,z,?_,r,recover,hc⟩
  exact survives p.more (fun d y => t.marked (y ∘ relative p k d))
    (fun d hd => t.complete _ (bad d (List.mem_cons_of_mem _ hd))) start

/-- No short-family restriction. Distinct words with the same gather
can have different patterns at the same lift. -/
structure Route where
  word : List Move
  budget : word.length ≤ 10
  d : Gather
  shape : Lift → RingId
  choices : Lift → List (Fin 24)

def Realizes (state : Start) (norm : Normalizers) (q : Route) : Prop :=
  ∀ x ci e, legal (state x ci e) → ∀ w ∈ q.choices e, ∃ b : Block,
    Orbit.From (· = run (state x ci e) q.word)
      (run (keyState (q.shape e) (norm w (x ∘ q.d ∘ ci))) (turns b))

/-- Each cleared bit requires one actual normalization certified at 22.
This permits conservative masks and arbitrary lists of additional words. -/
def Sound (norm : Normalizers) (miss : Route → Colours → Nat) (q : Route) : Prop :=
  ∀ y (e : Lift), (miss q y).testBit e.val = false →
    ∃ w ∈ q.choices e, solves (q.shape e,norm w y)

def pending (qs : List Route) (m : Route → Nat) :=
  qs.foldl (fun bits q => bits &&& m q) (2^81 - 1)

private theorem cleared (qs : List Route) (m : Route → Nat) (e : Lift)
    (h : (pending qs m).testBit e.val = false) :
    ∃ q ∈ qs, (m q).testBit e.val = false := by
  have initial : (2^81 - 1 : Nat).testBit e.val = true := by
    rw [Nat.testBit_two_pow_sub_one]
    exact decide_eq_true e.isLt
  unfold pending at h
  generalize (2^81 - 1 : Nat) = bits at h initial
  induction qs generalizing bits with
  | nil => simp [initial] at h
  | cons q qs ih =>
    cases bit : (m q).testBit e.val with
    | false => exact ⟨q,List.mem_cons_self,bit⟩
    | true =>
      obtain ⟨r,hr,hit⟩ := ih (bits &&& m q) h (by rw [Nat.testBit_and,initial,bit];rfl)
      exact ⟨r,List.mem_cons_of_mem _ hr,hit⟩

/-- The sufficient direction of the implementation's per-pattern test.
A database bit at any of the 27 shapes must certify all shifts at 22. -/
theorem fromDatabase {norm : Normalizers} {miss : Route → Colours → Nat}
    {q : Route} (db : Colours → Nat)
    (complete : ∀ y (k : RingId), (db y).testBit k.val = true → solves (k,y))
    (test : ∀ y (e : Lift), (q.choices e).all (fun w =>
      !(db (norm w y)).testBit (q.shape e).val) = true →
      (miss q y).testBit e.val = true) : Sound norm miss q := by
  intro y e clear
  apply Classical.byContradiction
  intro none
  apply Bool.false_ne_true (clear.symm.trans (test y e ?_))
  apply List.all_eq_true.mpr
  intro w hw
  cases bit : (db (norm w y)).testBit (q.shape e).val with
  | false => rfl
  | true => exact False.elim (none ⟨w,hw,complete _ _ bit⟩)

def remaining (qs : List Route) (miss : Route → Colours → Nat)
    (p : Plan) (k : Perm) (a : Action) (z : Colours) :=
  pending qs (fun q => miss q (a.apply (z ∘ relative p k q.d)))

theorem cleared32 {norm : Normalizers} {state : Start}
    {qs : List Route} {miss : Route → Colours → Nat}
    (proofs : ∀ q ∈ qs, Realizes state norm q ∧ Sound norm miss q)
    (p : Plan) (k : Perm) (a : Action) (z : Colours) (e : Lift)
    (clear : (remaining qs miss p k a z).testBit e.val = false)
    (hs : legal (state (input p k a z) (inverseCorner k a) e)) :
    within (state (input p k a z) (inverseCorner k a) e) 32 := by
  obtain ⟨q,hq,bit⟩ := cleared qs _ e clear
  rw [unfoldRoute] at bit
  obtain ⟨w,hw,finish⟩ := (proofs q hq).2 _ e bit
  obtain ⟨b,hb⟩ := (proofs q hq).1 _ _ e hs w hw
  apply prepend (RawOrbit.undo (legal_run hs q.word) hb (finish b))
  have := q.budget
  omega

/-- The first sieve need not be empty. A surviving pair is checked for
each rotation and lift, with independent word and normalizer choices. -/
theorem refined32 {t : Table} {norm : Normalizers} (cert : Uniform.Covers t norm)
    (p : Plan) (state : Start)
    (routes : ∀ d ∈ p.routes, ∀ x c e, legal (state x (t.cornerInv c) e) →
      Entrance norm (state x (t.cornerInv c) e) (x ∘ d ∘ t.cornerInv c))
    {qs : List Route} {miss : Route → Colours → Nat}
    (proofs : ∀ q ∈ qs, Realizes state norm q ∧ Sound norm miss q)
    (zero : ∀ j z, z ∈ sieve t p j → ∀ r,
      remaining qs miss p (t.fixed j) (t.rotation r) z = 0) :
    ∀ x c e, legal (state x (t.cornerInv c) e) → within (state x (t.cornerInv c) e) 32 := by
  intro x c e hs
  rcases splitPair t p x c with ⟨d,hd,out⟩ | ⟨j,z,hz,r,hx,hc⟩
  · exact Entrance.finish cert hs out (routes d hd x c e hs)
  rw [hx,hc] at hs ⊢
  exact cleared32 proofs p _ _ z e (by rw [zero j z hz r];simp) hs

end Fto.Physical.Refinement
