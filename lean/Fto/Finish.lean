import Fto.Reduction

namespace Fto.Finish

/- A fixed Chen orbit can be indexed by the A-only group. The results below
   only use upper bounds on the cost of moving from one index to another.
   The same shift table can therefore be reused across orbits. -/
variable {α : Type} {place : α → State} {gap : α → α → Nat}

def Transport (place : α → State) (gap : α → α → Nat) : Prop :=
  ∀ i j, ∃ w : List Move, w.length ≤ gap i j ∧ run (place i) w = place j

theorem shift (ht : Transport place gap) {i j : α} {n budget : Nat}
    (hj : within (place j) n) (hcost : gap i j + n ≤ budget) :
    within (place i) budget := by
  obtain ⟨w,hw,hp⟩ := ht i j
  exact prepend (u := w) (n := n) (by rw [hp]; exact hj) (by omega)

/-- Each anchor supplies an orbit index and a certified solution length. -/
structure Cover (α : Type) where
  place : α → State
  gap : α → α → Nat
  moves : Transport place gap
  anchors : List (α × Nat)
  valid : ∀ a ∈ anchors, within (place a.1) a.2

namespace Cover
variable (c : Cover α)

def miss (i : α) (budget : Nat) :=
  ∀ a ∈ c.anchors, budget < c.gap i a.1 + a.2

theorem necessary {i : α} {budget : Nat} (h : ¬within (c.place i) budget) :
    c.miss i budget := by
  intro a ha
  exact Nat.lt_of_not_ge fun le => h (shift c.moves (c.valid a ha) le)

/-- Start with the short list of shifts missed by one anchor. Intersect
    that list with the failures for all other anchors. -/
def remaining (tail : List α) (budget : Nat) : List α :=
  tail.filter fun i => c.anchors.all fun a => decide (budget < c.gap i a.1 + a.2)

theorem member (i : α) (tail : List α) (budget : Nat) :
    i ∈ c.remaining tail budget ↔ i ∈ tail ∧ c.miss i budget := by
  simp only [remaining, List.mem_filter, List.all_eq_true, decide_eq_true_eq, miss]

theorem sparse {first : α × Nat} (hf : first ∈ c.anchors) {budget : Nat} {tail : List α}
    (htail : ∀ i, budget < c.gap i first.1 + first.2 → i ∈ tail)
    {i : α} (h : ¬within (c.place i) budget) : i ∈ c.remaining tail budget :=
  (c.member i tail budget).mpr ⟨htail i (c.necessary h first hf),c.necessary h⟩

theorem complete {first : α × Nat} (hf : first ∈ c.anchors) {budget : Nat} {tail : List α}
    (htail : ∀ i, budget < c.gap i first.1 + first.2 → i ∈ tail)
    (direct : ∀ i ∈ c.remaining tail budget, within (c.place i) budget) :
    ∀ i, within (c.place i) budget := by
  intro i
  exact Classical.byContradiction fun h => h (direct i (c.sparse hf htail h))
end Cover

/- Relative-shift test. If gap i j is the cost of i⁻¹j and j⁻¹k = d,
   then i⁻¹k = (i⁻¹j)d. Only the short list of expensive elements
   relative to j needs to be tested. No assumptions on the exactness
   of costs or the order of the group are needed. -/
theorem pair {β : Type} (ht : Transport place gap)
    (rel : α → α → β) (cost : β → Nat) (hg : ∀ i j, gap i j = cost (rel i j))
    {j k : α} {m n budget : Nat} (hj : within (place j) m) (hk : within (place k) n)
    (translate : β → β) (htrans : ∀ i, rel i k = translate (rel i j))
    (tail : List β) (htail : ∀ x, budget < cost x + m → x ∈ tail)
    (test : tail.all (fun x => decide (cost (translate x) + n ≤ budget)) = true) :
    ∀ i, within (place i) budget := by
  intro i
  by_cases h : gap i j + m ≤ budget
  · exact shift ht hj h
  rw [hg] at h
  have hmem := htail (rel i j) (by omega)
  apply shift ht hk
  rw [hg,htrans]
  exact of_decide_eq_true (List.all_eq_true.mp test _ hmem)

/- An entrance move can be combined with a move on the same face in the
   solution even when turns on the opposite face intervene. -/
def sameFace (m n : Move) : Prop := n = m ∨ n = inverse m

def opposite (m : Move) : Move :=
  Fin.ofNat 16 (match m.val % 8 with
    | 0 => 7 | 1 => 6 | 2 => 3 | 3 => 2
    | 4 => 5 | 5 => 4 | 6 => 1 | _ => 0)

def commute (m n : Move) : Prop := ∀ i : Site, src m (src n i) = src n (src m i)

set_option maxHeartbeats 6000000 in
theorem opposite_commutes : ∀ m, commute m (opposite m) ∧
    commute m (inverse (opposite m)) := by
  unfold commute
  decide +kernel

theorem slide (x : State) (m : Move) (p : List Move) (h : ∀ n ∈ p, commute m n) :
    run (step x m) p = step (run x p) m := by
  induction p generalizing x with
  | nil => rfl
  | cons n p ih =>
    have he : step (step x m) n = step (step x n) m := by
      funext i
      exact congrArg x (h n (by simp) i)
    change run (step (step x m) n) p = step (run (step x n) p) m
    rw [he]
    exact ih _ (fun z hz => h z (List.mem_cons_of_mem _ hz))

theorem fuse {x : State} {m n : Move} {k : Nat}
    (hf : sameFace m n) (h : within (step (step x m) n) k) :
    within x (k+1) := by
  rcases hf with hf | hf <;> subst n
  · have hs : step (step x m) m = step x (inverse m) := by
      have ht := undo_step (step (step x m) m) m
      rw [triple_step] at ht
      exact ht.symm
    rw [hs] at h
    exact prepend (u := [inverse m]) h (by simp; omega)
  · rw [undo_step] at h
    exact weaken h (by omega)

theorem join {x : State} {m n : Move} {u p : List Move} {k : Nat}
    (hc : ∀ g ∈ p, commute m g) (hf : sameFace m n)
    (h : within (step (run (step (run x u) m) p) n) k) :
    within x (u.length + p.length + 1 + k) := by
  rw [slide _ _ _ hc] at h
  have he := fuse hf h
  exact prepend (u := u ++ p) (n := k + 1) (by rw [run_append]; exact he)
    (by rw [List.length_append]; omega)

variable {ι : Type}

/-- Necessary tests at depth d for a counterexample to the local budget d + 22.
    The shell may be any overestimate of the targets still lacking a 22-move
    certificate. A search can omit tests or use only some of the possible
    paths, producing a superset of the survivors. -/
structure Survives (a : Atlas) (shell : State → Prop) (db : ι → Cover α)
    (d : Nat) (x : State) : Prop where
  short : ∀ (w : List Move) b j, w.length < d →
    a.label (a.project (run x w) b) ≠ some j
  alternate : ∀ (w : List Move) b j, w.length = d →
    a.label (a.project (run x w) b) = some j → shell (run x w)
  shifts : ∀ (w : List Move) i h, w.length ≤ d → run x w = (db i).place h →
    (db i).miss h (d + 22 - w.length)
  boundary : ∀ (u : List Move) (m : Move) (p : List Move) (n : Move) k,
    u.length + 1 = d → (∀ g ∈ p, commute m g) → sameFace m n →
    p.length + 1 + k ≤ 23 → ¬within (step (run (step (run x u) m) p) n) k

def ShellBound (a : Atlas) (shell : State → Prop) :=
  ∀ x b j, legal x → a.label (a.project x b) = some j → ¬shell x → within x 22

theorem survive {a : Atlas} {shell : State → Prop} {db : ι → Cover α}
    (base : a.finish (fun _ => True) 23) (bound : ShellBound a shell)
    {d : Nat} {x : State} (hx : legal x) (bad : ¬within x (d + 22)) :
    Survives a shell db d x := by
  constructor
  · intro w b j hw h
    exact bad (prepend (base _ b j (legal_run hx w) h trivial) (by omega))
  · intro w b j hw h
    exact Classical.byContradiction fun he =>
      bad (prepend (bound _ b j (legal_run hx w) h he) (by omega))
  · intro w i h hw hh
    apply (db i).necessary
    intro sol
    rw [← hh] at sol
    exact bad (prepend sol (by omega))
  · intro u m p n k hu hc hf hk sol
    exact bad (weaken (join hc hf sol) (by omega))

/-- Grow the search from a hard terminal t. An extension must increase
    the projection depth by one and survive the tests at the new depth. -/
inductive Cone (a : Atlas) (b : Side) (shell : State → Prop) (db : ι → Cover α)
    (t : State) : Nat → State → Prop
  | root : a.depth (a.project t b) = 0 → Survives a shell db 0 t → Cone a b shell db t 0 t
  | up {d : Nat} {y x : State} : Cone a b shell db t d y → (m : Move) → x = step y m →
      a.depth (a.project x b) = d+1 → Survives a shell db (d+1) x →
      Cone a b shell db t (d+1) x

theorem reverseSearch {a : Atlas} {shell : State → Prop} (db : ι → Cover α)
    (hl : a.lifts) (hd : a.descent)
    (base : a.finish (fun _ => True) 23) (bound : ShellBound a shell)
    {x : State} {b : Side} {j : Label} (hx : legal x) (hm : a.marked (a.project x b) j)
    (bad : ¬within x (a.depth (a.project x b) + 22)) :
    ∃ t, legal t ∧ a.label (a.project t b) = some j ∧ shell t ∧
      Cone a b shell db t (a.depth (a.project x b)) x := by
  generalize he : a.depth (a.project x b) = d at bad ⊢
  induction d generalizing x with
  | zero =>
    rcases hd _ _ hm with ⟨_,hlabel⟩ | ⟨_,_,h,_⟩
    · have hf : shell x :=
        Classical.byContradiction fun h => bad (bound x b j hx hlabel h)
      exact ⟨x,hx,hlabel,hf,.root he (survive base bound hx bad)⟩
    · omega
  | succ d ih =>
    rcases hd _ _ hm with ⟨h,_⟩ | ⟨r,hr,hdepth,hm'⟩
    · omega
    obtain ⟨m,hp⟩ := hl x b r hx hr
    rw [← hp] at hdepth hm'
    have hb : ¬within (step x m) (d + 22) :=
      fun sol => bad (prepend (u := [m]) sol (by simp; omega))
    obtain ⟨t,ht,htl,hf,hc⟩ := ih (x := step x m) (legal_run hx [m]) hm' (by omega) hb
    exact ⟨t,ht,htl,hf,.up hc (inverse m) (undo_step x m).symm he (survive base bound hx bad)⟩

/-- Alternative to a uniform 22-move guarantee. Only the sources left by
    ten increasing steps from selected shell elements need direct solutions.
    A 23-move terminal can safely remain in the shell. -/
theorem reduce32 {a : Atlas} {shell : State → Prop} {db : ι → Cover α}
    (hl : a.lifts) (hd : a.descent) (hc : a.filterOK)
    (exceptions : ∀ x, legal x → a.exceptional x → within x 32)
    (base : a.finish (fun _ => True) 23) (bound : ShellBound a shell)
    (direct : ∀ t b j x, legal t → a.label (a.project t b) = some j → Atlas.chosen j →
      shell t → Cone a b shell db t 10 x → within x 32) : upper 32 := by
  intro x hx
  rcases hc x hx with he | ⟨b,j,hm,h⟩
  · exact exceptions x hx he
  rcases h with h | ⟨h,hj⟩
  · obtain ⟨w,hw,hw'⟩ := a.route hl hd b j x hx hm
    exact prepend (base _ _ _ (legal_run hx w) hw' trivial) (by omega)
  apply Classical.byContradiction
  intro bad
  have hb : ¬within x (a.depth (a.project x b) + 22) := by rw [h]; exact bad
  obtain ⟨t,ht,htl,hf,hcone⟩ := reverseSearch db hl hd base bound hx hm hb
  rw [h] at hcone
  exact bad (direct t b j x ht htl hj hf hcone)

end Fto.Finish
