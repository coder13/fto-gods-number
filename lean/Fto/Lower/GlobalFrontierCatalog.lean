import Fto.Lower.Normal
import Fto.Lower.GlobalFrontierOverlap

/-! Shared exact prefixes for the 11+12 intermediate-pattern test.
The shell identity is on all 60 sites. The cardinalities and orbit
ranking in the last theorem are still supplied by native computation. -/
namespace Fto.Lower.GlobalFrontierCatalog
open GlobalFrontierOverlap

def ball (d : Nat) (x : State) : Prop :=
  ∃ (s : State) (w : List Move), goal s ∧ w.length ≤ d ∧ run s w = x

def shell (d : Nat) (x : State) : Prop := ball (d+1) x ∧ ¬ ball d x

theorem with_tail {s x : State} {r k : Nat} (h : ball r s)
    {w : List Move} (l : w.length ≤ k) (e : run s w = x) : ball (r+k) x := by
  obtain ⟨a,p,g,b,rfl⟩ := h
  exact ⟨a,p++w,g,by rw [List.length_append]; omega,by rw [run_append]; exact e⟩

/-- A shorter prefix ending at the same full state could replace
the prefix of a shortest scramble, even if its starting frame changes. -/
theorem cutoff (r k : Nat) (x : State) :
    ball (r+1+k) x ↔ ball r x ∨
      ∃ (s : State) (w : List Move), shell r s ∧ normal w ∧
        w.length ≤ k ∧ run s w = x := by
  constructor
  · intro h
    by_cases old : ball r x
    · exact Or.inl old
    right
    obtain ⟨d,⟨f,u,g,l,e⟩,least⟩ := minimum (P := fun i => ball i x) h
    have le := least _ h
    have low : r < u.length := Nat.lt_of_not_ge fun p => old ⟨f,u,g,p,e⟩
    let y := run f (u.take (r+1))
    let q := u.drop (r+1)
    have length : q.length = u.length - (r+1) := List.length_drop
    have ey : run y q = x := by
      unfold y q
      rw [← run_append,List.take_append_drop,e]
    have small : ¬ ball r y := by
      intro prior
      have := least _ (with_tail prior (Nat.le_refl q.length) ey)
      omega
    obtain ⟨v,b,t,n⟩ := normalize y q
    refine ⟨y,v,⟨⟨f,u.take (r+1),g,?_,rfl⟩,small⟩,n,by omega,t.trans ey⟩
    rw [List.length_take]
    exact Nat.min_le_left _ _
  · rintro (⟨a,p,g,l,e⟩ | ⟨s,w,b,_,l,e⟩)
    · exact ⟨a,p,g,by omega,e⟩
    · exact with_tail b.1 l e

/-- The native search reconstructs the same radius using either split. -/
theorem same_ball (x : State) :
    (ball 7 x ∨ ∃ s w, shell 7 s ∧ normal w ∧ w.length ≤ 3 ∧ run s w = x) ↔
    (ball 8 x ∨ ∃ s w, shell 8 s ∧ normal w ∧ w.length ≤ 2 ∧ run s w = x) :=
  (cutoff 7 3 x).symm.trans (cutoff 8 2 x)

/-- The native table bounds every unexamined score by c. Charge the
positive excess above c only for the examined items. -/
theorem charge {α : Type} (xs : List α) (a b : α → Nat) (c : Nat) :
    total xs a + 59290000 * total xs b ≤
      c * xs.length + total xs (fun i => a i + 59290000 * b i - c) := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    simp only [total,List.map_cons,List.sum_cons,List.length_cons,Nat.mul_add,Nat.mul_one] at *
    omega

theorem necessary {α : Type} (xs : List α) (a b : α → Nat)
    (global : 31408133379194880000000 ≤ total xs a)
    (rare : 529737449472000 ≤ total xs b)
    (excess : total xs (fun i => a i + 59290000 * b i - 64551929885019302112)
        ≤ 229116821749983124560) : 970 ≤ xs.length := by
  have := charge xs a b 64551929885019302112
  omega

/-- Search simultaneously from a set of complete prefix states.
In a shortest continuation, every initial segment reaches its
endpoint as cheaply as any other seed could. This also holds for
the first block of turns on an opposite pair. -/
theorem first_block (seed : State → Prop) (x : State) (k : Nat)
    (h : ∃ s w, seed s ∧ (w : List Move).length ≤ k ∧ run s w = x) :
    ∃ s w, seed s ∧ (w : List Move).length ≤ k ∧ run s w = x ∧ normal w ∧
      ∀ u v, w = u ++ v → ∀ t q, seed t → run t q = run s u → u.length ≤ q.length := by
  let P := fun n => ∃ s w, seed s ∧ (w : List Move).length ≤ n ∧ run s w = x
  obtain ⟨n,⟨s,p,hs,hp,e⟩,best⟩ := minimum (P := P) (n := k) h
  obtain ⟨w,hw,r,norm⟩ := normalize s p
  have equ := r.trans e
  refine ⟨s,w,hs,Nat.le_trans hw (Nat.le_trans hp (best _ h)),equ,norm,?_⟩
  intro u v eq t q ht hq
  subst w
  have shorter : run t (q ++ v) = x := by rw [run_append,hq,← run_append,equ]
  have bound := best (q ++ v).length ⟨t,q ++ v,ht,Nat.le_refl _,shorter⟩
  rw [List.length_append] at hw bound
  omega

/-- Any equally cheap representative at a shared block endpoint
can take the entire remaining suffix with the same cost. -/
theorem shared_tail {s t : State} {u q : List Move}
    (e : run s u = run t q) (l : u.length = q.length) (v : List Move) :
    run s (u ++ v) = run t (q ++ v) ∧ (u ++ v).length = (q ++ v).length := by
  simp only [run_append,e,List.length_append,l,and_self]

/-- The four opposite-face pairs used in the cross-axis pass. -/
def axis (a : Move) : Nat :=
  match face a with
  | 0 | 7 => 0
  | 1 | 6 => 1
  | 2 | 3 => 2
  | _ => 3

private theorem different : ∀ a b, axis a ≠ axis b → allow a b = true := by
  decide +kernel

def off (a : Move) (v : List Move) : Prop :=
  ∀ b w, v = b :: w → axis a ≠ axis b

private theorem prepend {a v} (n : normal v) (h : off a v) : normal (a :: v) := by
  intro p i j q e
  cases p with
  | nil =>
    have eq := List.cons.inj e
    exact different i j (eq.1 ▸ h j q eq.2)
  | cons b p => exact n p i j q (List.cons.inj e).2

/-- From two different incoming axes there is always a choice that
permits the full normal tail as a sequence of subsequent blocks. -/
theorem across (a b : Move) (s t : State) (v : List Move)
    (e : step s a = step t b) (d : axis a ≠ axis b) (n : normal v) :
    (off a v ∧ normal (a :: v) ∨ off b v ∧ normal (b :: v)) ∧
    run s (a :: v) = run t (b :: v) := by
  refine ⟨?_,by simp only [run,List.foldl_cons,e]⟩
  have choice : off a v ∨ off b v := by
    cases v with
    | nil => exact Or.inl (by intro _ _ eq; cases eq)
    | cons c v =>
      by_cases h : axis a = axis c
      · right
        intro j q eq
        exact fun hh => d (h.trans ((congrArg axis (List.cons.inj eq).1).trans hh.symm))
      · left
        intro j q eq
        exact fun hh => h (hh.trans (congrArg axis (List.cons.inj eq).1).symm)
  rcases choice with ha | hb
  · exact Or.inl ⟨ha,prepend n ha⟩
  · exact Or.inr ⟨hb,prepend n hb⟩

/-- Even if all completed families in the target orbit avoid the plan,
and every extra family contributes its largest possible spatial mass,
this many extra families have at least one uncovered position. -/
theorem residual (charged complete extra : Nat)
    (cover : 6 * 132434362368000 ≤ charged + complete + extra * (48 * 11520))
    (paths : charged ≤ 6 * 132371233172736)
    (known : complete ≤ 32 * (6 * 11520)) : 684992 ≤ extra := by
  omega

def action : List Move → Site → Site
  | [], i => i
  | a :: w, i => src a (action w i)

private theorem source_at (s : State) (w : List Move) (i : Site) :
    run s w i = s (action w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih => exact ih (step s a)

/-- Matching the complete site permutation makes a suffix replacement
valid simultaneously on every state reached by any earlier prefix. -/
theorem same_ending (s : State) (p u v : List Move) (e : action u = action v) :
    run s (p ++ u) = run s (p ++ v) := by
  rw [run_append,run_append]
  funext i
  rw [source_at (run s p) u i,source_at (run s p) v i,e]

theorem ending_residual (charged complete extra : Nat)
    (cover : 6 * 132434362368000 ≤ charged + complete + extra * (48 * 11520))
    (paths : charged + 6 * 730238069928 + 1474328151552 ≤ 6 * 133395828321800)
    (known : complete ≤ 32 * (6 * 11520)) : 157261 ≤ extra := by
  omega

#print axioms same_ending
#print axioms ending_residual
#print axioms residual
#print axioms across
#print axioms same_ball
#print axioms first_block
#print axioms shared_tail
#print axioms necessary
end Fto.Lower.GlobalFrontierCatalog
