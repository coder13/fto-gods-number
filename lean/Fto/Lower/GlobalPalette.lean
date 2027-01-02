import Fto.Lower.Search

/-! Group starts sharing the same edge row and unnamed centre triples.
The template only filters solutions. The inverse replay determines the
actual assignment and corners for each hit. -/
namespace Fto.Lower.GlobalPalette
open Orbit

def FixesEdges (f : Nat → Nat) : Prop :=
  ∀ z, 24 ≤ z → z < 36 → f z = z

/-- The same relabelling is used at every site. Even a non-injective
relabelling suffices for the filter when we replay the full start. -/
def Shares (base x : State) : Prop :=
  ∃ f, FixesEdges f ∧ body base = f ∘ body x

def triple (i : Site) : Site := Fin.ofNat 60 (i.val / 3 * 3)

def Passes (t : State) (r : Fin 12) : Prop :=
  (∀ i : Site, 24 ≤ i.val → i.val < 36 → t i = frame r i) ∧
  (∀ i : Site, 36 ≤ i.val → t i = t (triple i))

private theorem relabel (f : Nat → Nat) (x : State) (w : List Move) :
    run (f ∘ x) w = f ∘ run x w := by
  induction w generalizing x with
  | nil => rfl
  | cons m w ih => exact ih (step x m)

set_option maxHeartbeats 20000000 in
private theorem rows : ∀ (r : Fin 12) (i : Site),
    (24 ≤ i.val → i.val < 36 → 24 ≤ frame r i ∧ frame r i < 36) ∧
    (36 ≤ i.val → body (frame r) i = body (frame r) (triple i)) := by
  decide +kernel

theorem passes {base x : State} {w : List Move} {r : Fin 12}
    (h : Shares base x) (e : run x w = frame r) :
    Passes (run (body base) w) r := by
  obtain ⟨f,hf,b⟩ := h
  rw [b,relabel,← body_run,e]
  constructor
  · intro i l u
    obtain ⟨a,c⟩ := (rows r i).1 l u
    simpa [body,Nat.not_lt.mpr l] using hf _ a c
  · intro i l
    exact congrArg f ((rows r i).2 l)

/-- Shared enumeration followed by exact replay. A passing test alone
never credits the other colour assignments or other corner rows. -/
theorem exact_scan {base x : State} (h : Shares base x) (n : Nat) :
    within x n ↔ ∃ (w : List Move) (r : Fin 12),
      w.length ≤ n ∧ normal w ∧ Passes (run (body base) w) r ∧
      x = run (frame r) (undo w) := by
  constructor
  · rintro ⟨u,l,r,e⟩
    obtain ⟨w,le,he,norm⟩ := normalize x u
    exact ⟨w,r,Nat.le_trans le l,norm,passes h (he.trans e),
      (run_eq _ _ _).mp (he.trans e)⟩
  · rintro ⟨w,r,l,_,_,e⟩
    exact ⟨w,l,r,(run_eq _ _ _).mpr e⟩

/-- Only the equality pattern matters to the centre filter. -/
def RenamingSafe (pass : Gate) : Prop :=
  ∀ (d : Nat) (b : State) (f : Nat → Nat), FixesEdges f →
    (∀ i j, f i = f j → i = j) → pass d b → pass d (f ∘ b)

def Reports (out : State → Prop) (b : State) (p : List Move) : Prop :=
  ∀ r, Passes b r → out (run (frame r) (undo p))

/-- One tree for all assignments. The output key includes all 60 sites. -/
def SharedTree (pass : Gate) (out : State → Prop) : Nat → State → List Move → Prop
  | 0, b, p => pass 0 b → Reports out b p
  | d+1, b, p => pass (d+1) b → Reports out b p ∧
    ∀ m, nextOK p m = true → SharedTree pass out d (step b m) (p ++ [m])

private theorem specialize {pass : Gate} {out : State → Prop} {x base : State}
    {f : Nat → Nat} (fix : FixesEdges f) (inj : ∀ i j, f i = f j → i = j)
    (same : body base = f ∘ body x) (lift : RenamingSafe pass)
    (d : Nat) (p : List Move)
    (tree : SharedTree pass out d (run (body base) p) p) :
    Tree pass (fun k => corners x = k → out x) d (run (body x) p) p := by
  have carry : ∀ p n, pass n (run (body x) p) → pass n (run (body base) p) := by
    intro p n hp
    rw [same,relabel]
    exact lift n _ f fix inj hp
  have record : ∀ p, Reports out (run (body base) p) p →
      ∀ r, run (body x) p = body (frame r) → corners x = key r p → out x := by
    intro p report r hb hc
    have e := (match_iff x p r).mpr ⟨hb,hc⟩
    have h := report r (passes ⟨f,fix,same⟩ e)
    rwa [← (run_eq _ _ _).mp e] at h
  induction d generalizing p with
  | zero => exact fun h => record p (tree (carry p _ h))
  | succ d ih =>
    intro hp
    obtain ⟨emit,child⟩ := tree (carry p _ hp)
    refine ⟨record p emit,?_⟩
    intro m hm
    have e : ∀ b, run b (p ++ [m]) = step (run b p) m :=
      fun b => run_append b p [m]
    rw [← e]
    apply ih (p ++ [m])
    rw [e]
    exact child m hm

/-- Conditional lower bound. Constructing the tree certificate and proving
the two gate properties are separate obligations for an actual run. -/
theorem exclude_shared {pass : Gate} {out : State → Prop} {x base : State}
    {f : Nat → Nat} (fix : FixesEdges f) (inj : ∀ i j, f i = f j → i = j)
    (same : body base = f ∘ body x) (safe : Safe pass) (lift : RenamingSafe pass)
    (tree : SharedTree pass out 23 (body base) []) (hs : legal x) (missing : ¬ out x) :
    ¬ within x 23 ∧ ¬ upper 23 := by
  apply exclude23 safe (s := x) rfl hs (specialize fix inj same lift 23 [] tree)
  exact fun h => missing (h rfl)

#print axioms exact_scan
#print axioms exclude_shared
end Fto.Lower.GlobalPalette
