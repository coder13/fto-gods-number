import Fto.RemainingBound

namespace Fto.Physical.Uniform
open Algebra Coverage KeyBatch

/-- Pullbacks compose in array lookup order. The fixed corner uses
the inverse law in the opposite direction to the first route. -/
structure Perm where
  val : Tip → Tip
  inv : Tip → Tip
  cancel : ∀ i, val (inv i) = i
  reverse : ∀ i, inv (val i) = i

structure Action where
  pos : Perm
  col : Nat → Nat
  uncol : Nat → Nat
  restore : ∀ a, col (uncol a) = a
  undo : ∀ a, uncol (col a) = a

def Action.apply (a : Action) (x : Colours) : Colours := a.col ∘ x ∘ a.pos.val

theorem Action.injective (a : Action) {x y : Colours} (h : a.apply x = a.apply y) :
    x = y := by
  funext i
  have e := congrFun h (a.pos.inv i)
  simp only [apply, Function.comp_apply, a.pos.cancel] at e
  simpa only [a.undo] using congrArg a.uncol e

/-- The forward checks on the stored failure list imply reverse closure. -/
theorem Action.reflect (a : Action) {u : List Colours} (unique : u.Nodup)
    (closed : ∀ x ∈ u, a.apply x ∈ u) {x} (h : a.apply x ∈ u) : x ∈ u := by
  apply Classical.byContradiction
  intro missing
  have nd : ((x :: u).map a.apply).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_cons.mpr ⟨missing,unique⟩).imp
      (fun ne eq => ne (a.injective eq))
  have sub : (x :: u).map a.apply ⊆ u := by
    intro z hz
    obtain ⟨y,hy,rfl⟩ := List.mem_map.mp hz
    rcases List.mem_cons.mp hy with rfl | hy
    · exact h
    · exact closed _ hy
  have bound := nd.length_le_of_subset sub
  simp at bound
  omega

structure Table where
  failures : List Colours
  unique : failures.Nodup
  marked : Colours → Bool
  complete : ∀ x ∈ failures, marked x = true
  fixed : Fin 960 → Perm
  rotation : Fin 12 → Action
  closed : ∀ r x, x ∈ failures → (rotation r).apply x ∈ failures
  cornerInv : Fin 11520 → Tip → Tip
  span : ∀ c, ∃ j r, cornerInv c = (fixed j).inv ∘ (rotation r).pos.val

structure Plan where
  first : Perm
  more : List (Tip → Tip)

def Plan.routes (p : Plan) := p.first.val :: p.more

def relative (p : Plan) (c : Perm) (d : Tip → Tip) :=
  c.val ∘ p.first.inv ∘ d ∘ c.inv

def sieve (t : Table) (p : Plan) (j : Fin 960) :=
  p.more.foldl (fun live d =>
    live.filter fun y => t.marked (y ∘ relative p (t.fixed j) d)) t.failures

private theorem survives {α : Type} (ds : List α) (keep : α → Colours → Bool)
    {x : Colours} (pass : ∀ d ∈ ds, keep d x = true)
    {live : List Colours} (start : x ∈ live) :
    x ∈ ds.foldl (fun ys d => ys.filter (keep d)) live := by
  induction ds generalizing live with
  | nil => exact start
  | cons d ds ih =>
    exact ih (fun z hz => pass z (List.mem_cons_of_mem _ hz))
      (List.mem_filter.mpr ⟨start,pass d List.mem_cons_self⟩)

/-- A common right position action on the inverse corner can be removed
by relabelling the input colours. Each surviving first-route colour is
then tested against the conjugated relative permutations. -/
theorem escape (t : Table) (p : Plan) (empty : ∀ j, sieve t p j = [])
    (x : Colours) (c : Fin 11520) :
    ∃ d ∈ p.routes, x ∘ d ∘ t.cornerInv c ∉ t.failures := by
  apply Classical.byContradiction
  intro none
  obtain ⟨j,r,hc⟩ := t.span c
  let a := t.rotation r
  let k := t.fixed j
  have bad (d) (hd : d ∈ p.routes) :
      a.uncol ∘ x ∘ d ∘ k.inv ∈ t.failures := by
    apply a.reflect t.unique (t.closed r)
    have mem : x ∘ d ∘ t.cornerInv c ∈ t.failures :=
      Classical.byContradiction (fun miss => none ⟨d,hd,miss⟩)
    rw [hc] at mem
    have eq : a.apply (a.uncol ∘ x ∘ d ∘ k.inv) = x ∘ d ∘ k.inv ∘ a.pos.val := by
      funext i
      simp only [Action.apply, Function.comp_apply, a.restore]
    rw [eq]
    exact mem
  let y := a.uncol ∘ x ∘ p.first.val ∘ k.inv
  have start : y ∈ t.failures := bad _ List.mem_cons_self
  have pass (d) (hd : d ∈ p.more) : t.marked (y ∘ relative p k d) = true := by
    have eq : y ∘ relative p k d = a.uncol ∘ x ∘ d ∘ k.inv := by
      funext i
      simp only [y,relative,Function.comp_apply]
      rw [k.reverse,p.first.cancel]
    rw [eq]
    exact t.complete _ (bad d (List.mem_cons_of_mem _ hd))
  have hit : y ∈ sieve t p j :=
    survives p.more (fun d z => t.marked (z ∘ relative p k d)) pass start
  rw [empty j] at hit
  contradiction

abbrev Normalizers := Fin 24 → Colours → Colours

/-- Every missing short-key certificate, under every normalizer,
must be included in the common failure list. -/
def Covers (t : Table) (norm : Normalizers) : Prop :=
  ∀ y k w, shortKey (k,norm w y) → ¬ solves (k,norm w y) → y ∈ t.failures

/-- A physical witness specifies the actual entrance word and the
normalized, shifted endpoint. Both may vary with the edge lift. -/
def Entrance (norm : Normalizers) (s : State) (y : Colours) : Prop :=
  ∃ (word : List Move) (k : RingId) (w : Fin 24) (a : Block),
    word.length ≤ 10 ∧ shortKey (k,norm w y) ∧
    Orbit.From (· = run s word) (run (keyState k (norm w y)) (turns a))

theorem Entrance.finish {t : Table} {norm : Normalizers} (cert : Covers t norm)
    {s : State} (hs : legal s) {y : Colours} (miss : y ∉ t.failures)
    (entrance : Entrance norm s y) : within s 32 := by
  obtain ⟨word,k,w,a,len,short,endpoint⟩ := entrance
  have solved := Classical.byContradiction (fun bad => miss (cert _ k w short bad))
  exact prepend (RawOrbit.undo (legal_run hs word) endpoint (solved a)) (by omega)

theorem solve32 {t : Table} {norm : Normalizers} (cert : Covers t norm)
    {p : Plan} (empty : ∀ j, sieve t p j = [])
    {s : State} (hs : legal s) (x : Colours) (c : Fin 11520)
    (routes : ∀ d ∈ p.routes, Entrance norm s (x ∘ d ∘ t.cornerInv c)) : within s 32 := by
  obtain ⟨d,hd,miss⟩ := escape t p empty x c
  exact Entrance.finish cert hs miss (routes d hd)

/-- One sieve per projection suffices for every lift. The route that
escapes the failure set depends only on the colours and corner. -/
theorem uniform32 {t : Table} {norm : Normalizers} (cert : Covers t norm)
    {p : Plan} (empty : ∀ j, sieve t p j = [])
    (state : Colours → Fin 11520 → Fin 81 → State)
    (routes : ∀ d ∈ p.routes, ∀ x c e, legal (state x c e) →
      Entrance norm (state x c e) (x ∘ d ∘ t.cornerInv c)) :
    ∀ x c, ∃ d ∈ p.routes, x ∘ d ∘ t.cornerInv c ∉ t.failures ∧
      ∀ e, legal (state x c e) → within (state x c e) 32 := by
  intro x c
  obtain ⟨d,hd,miss⟩ := escape t p empty x c
  exact ⟨d,hd,miss,fun e hs => Entrance.finish cert hs miss (routes d hd x c e hs)⟩

end Fto.Physical.Uniform
