import Fto.Model

/-! A one-sided shell criterion for shared quotient searches. Quotient
edges may be spurious. We only need to project genuine solution paths.
The involution and adjacency below are on full rows, not just edges. -/
namespace Fto.Lower.SharedShell
variable {Q : Type} {E : Q → Q → Prop} {T : Q → Q} {q x y z : Q} {i j n : Nat}

inductive Walk (E : Q → Q → Prop) (x : Q) : Nat → Q → Prop
  | nil : Walk E x 0 x
  | snoc {i : Nat} {y z : Q} : Walk E x i y → E y z → Walk E x (i+1) z

theorem Walk.join (u : Walk E x i y) (v : Walk E y j z) : Walk E x (i+j) z := by
  induction v with
  | nil => exact u
  | snoc _ e ih => exact .snoc ih e

theorem Walk.cut (u : Walk E x (i+j) z) : ∃ y, Walk E x i y ∧ Walk E y j z := by
  induction j generalizing z with
  | zero => exact ⟨z,u,.nil⟩
  | succ j ih =>
    cases u with
    | snoc w e =>
      obtain ⟨y,a,b⟩ := ih w
      exact ⟨y,a,.snoc b e⟩

structure Mirror (E : Q → Q → Prop) (T : Q → Q) : Prop where
  sym : ∀ {x y : Q}, E x y → E y x
  twice : ∀ x, T (T x) = x
  map : ∀ {x y : Q}, E x y → E (T x) (T y)

theorem Walk.rev (M : Mirror E T) (u : Walk E x i y) : Walk E y i x := by
  induction u with
  | nil => exact .nil
  | @snoc i y z _ e ih =>
    rw [Nat.add_comm]
    exact Walk.join (.snoc .nil (M.sym e)) ih

theorem Walk.mirror (M : Mirror E T) (u : Walk E x i y) : Walk E (T x) i (T y) := by
  induction u with
  | nil => exact .nil
  | snoc _ e ih => exact .snoc ih (M.map e)

def Shell (E : Q → Q → Prop) (q : Q) (i : Nat) (x : Q) :=
  Walk E q i x ∧ ∀ j, j < i → ¬ Walk E q j x

def Next (E : Q → Q → Prop) (S : Q → Prop) (x : Q) := ∃ y, S y ∧ E y x

def Hit (E : Q → Q → Prop) (T : Q → Q) (rank : Q → Nat) (S : Q → Prop) (b : Nat) :=
  ∃ x y, S x ∧ S y ∧ rank x ≤ rank y ∧ Walk E (T x) b y

private theorem minimum (u : Walk E x n y) : ∃ k, k ≤ n ∧ Shell E x k y := by
  classical
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases h : ∃ j, j < n ∧ Walk E x j y
    · obtain ⟨j,lt,w⟩ := h
      obtain ⟨k,le,s⟩ := ih j lt w
      exact ⟨k,by omega,s⟩
    · exact ⟨n,Nat.le_refl n,u,fun j lt w => h ⟨j,lt,w⟩⟩

private theorem middleWith {r : Nat} {S : Q → Prop} (M : Mirror E T) (rank : Q → Nat)
    (h : Shell E (T q) (i+(j+r)) q)
    (first : ∀ x, Shell E q i x → S x)
    (last : ∀ x, Shell E q r x → S x) : Hit E T rank S j := by
  obtain ⟨x,a,v⟩ := h.1.cut
  obtain ⟨y,b,c⟩ := v.cut
  have left : Shell E q i (T x) := by
    refine ⟨by simpa only [M.twice] using a.mirror M,?_⟩
    intro k lt w
    have p : Walk E (T q) k x := by simpa only [M.twice] using w.mirror M
    exact h.2 (k+(j+r)) (by omega) (p.join v)
  have right : Shell E q r y := by
    refine ⟨c.rev M,?_⟩
    intro k lt w
    exact h.2 (i+(j+k)) (by omega) (a.join (b.join (w.rev M)))
  rcases Nat.le_total (rank (T x)) (rank y) with le|le
  · exact ⟨T x,y,first _ left,last _ right,le,by rwa [M.twice]⟩
  · exact ⟨y,T x,last _ right,first _ left,le,(b.rev M).mirror M⟩

private theorem middle (M : Mirror E T) (rank : Q → Nat)
    (h : Shell E (T q) (i+(j+i)) q) : Hit E T rank (Shell E q i) j :=
  middleWith M rank h (fun _ s => s) (fun _ s => s)

theorem Hit.zero {rank : Q → Nat} {S : Q → Prop} :
    Hit E T rank S 0 ↔ ∃ x y, S x ∧ S y ∧ rank x ≤ rank y ∧ T x = y := by
  constructor
  · rintro ⟨x,y,a,b,c,w⟩
    cases w
    exact ⟨_,_,a,b,c,rfl⟩
  · rintro ⟨x,_,a,b,c,rfl⟩
    exact ⟨_,_,a,b,c,.nil⟩

theorem Hit.one {rank : Q → Nat} {S : Q → Prop} :
    Hit E T rank S 1 ↔ ∃ x y, S x ∧ S y ∧ rank x ≤ rank y ∧ E (T x) y := by
  constructor
  · rintro ⟨x,y,a,b,c,w⟩
    cases w with
    | snoc p e =>
      cases p
      exact ⟨_,_,a,b,c,e⟩
  · rintro ⟨x,y,a,b,c,e⟩
    exact ⟨_,_,a,b,c,.snoc .nil e⟩

theorem successor (s : Shell E q (i+1) x) : Next E (Shell E q i) x := by
  cases s.1 with
  | snoc w e =>
    exact ⟨_,⟨w,fun j lt p => s.2 (j+1) (by omega) (.snoc p e)⟩,e⟩

/-- In an undirected graph the only already visited neighbours of
shell i lie in shells i and i-1. For i=0 the subtraction saturates. -/
theorem update (M : Mirror E T) :
    Shell E q (i+1) x ↔ Next E (Shell E q i) x ∧
      ¬ Shell E q i x ∧ ¬ Shell E q (i-1) x := by
  constructor
  · intro h
    exact ⟨successor h,fun p => h.2 i (by omega) p.1,
      fun p => h.2 (i-1) (by omega) p.1⟩
  · rintro ⟨⟨y,hy,e⟩,now,prev⟩
    refine ⟨.snoc hy.1 e,?_⟩
    intro j lt w
    obtain ⟨k,le,s⟩ := minimum w
    have near : i ≤ k+1 := by
      apply Nat.le_of_not_gt; intro h
      exact hy.2 (k+1) (by omega) (.snoc s.1 (M.sym e))
    rcases show k = i ∨ k = i-1 by omega with h|h
    · exact now (h ▸ s)
    · exact prev (h ▸ s)

/-- Passes at depths 0 through d suffice through length 2d+1. Only
the extra even length requires testing the successors of shell d.
Any rank works, including one which ignores corners and centres. -/
theorem noWalk (M : Mirror E T) (rank : Q → Nat) {d : Nat}
    (bound : n ≤ 2*d+2)
    (pass : ∀ i, i ≤ d → ∀ j, j ≤ 1 → ¬ Hit E T rank (Shell E q i) j)
    (extra : 2*d+2 ≤ n → ¬ Hit E T rank (Next E (Shell E q d)) 0) :
    ¬ Walk E (T q) n q := by
  intro w
  obtain ⟨k,le,s⟩ := minimum w
  by_cases last : k = 2*d+2
  · rw [show k = (d+1)+(0+(d+1)) by omega] at s
    obtain ⟨x,y,a,b,r,c⟩ := middle M rank s
    exact extra (by omega) ⟨x,y,successor a,successor b,r,c⟩
  · rw [show k = k/2+(k%2+k/2) by omega] at s
    exact pass (k/2) (by omega) (k%2) (by omega) (middle M rank s)

def TwoNext (E : Q → Q → Prop) (S : Q → Prop) (x : Q) :=
  Next E S x ∨ Next E (Next E S) x

private theorem two {d : Nat} (lo : d+1 ≤ i) (hi : i ≤ d+2)
    (s : Shell E q i x) : TwoNext E (Shell E q d) x := by
  rcases show i = d+1 ∨ i = d+2 by omega with h|h
  · subst i
    exact .inl (successor s)
  · subst i
    obtain ⟨y,p,e⟩ := successor s
    exact .inr ⟨y,successor p,e⟩

/-- The extra union must include cross terms. At length 2d+3 one
side can be in shell d+1 and the other in shell d+2. -/
theorem noWalkTwo (M : Mirror E T) (rank : Q → Nat) {d : Nat}
    (bound : n ≤ 2*d+4)
    (pass : ∀ i, i ≤ d → ∀ j, j ≤ 1 → ¬ Hit E T rank (Shell E q i) j)
    (extra : ¬ Hit E T rank (TwoNext E (Shell E q d)) 0) :
    ¬ Walk E (T q) n q := by
  intro w
  obtain ⟨k,le,s⟩ := minimum w
  by_cases small : k ≤ 2*d+1
  · exact noWalk M rank (by omega : k ≤ 2*d+2) pass (by intro h; omega) s.1
  · rw [show k = k/2+(0+((k+1)/2)) by omega] at s
    exact extra (middleWith M rank s (fun _ => two (by omega) (by omega))
      (fun _ => two (by omega) (by omega)))

private theorem project (blocked : ∀ k, k ≤ n → ¬ Walk E (T q) k q)
    (key : State → Q) (t : State) (start : key t = T q)
    (finish : ∀ s, goal s → key s = q)
    (turn : ∀ w m, E (key (run t w)) (key (step (run t w) m))) : ¬ within t n := by
  rintro ⟨w,len,g⟩
  have path : ∀ v u : List Move,
      Walk E (key (run t u)) v.length (key (run (run t u) v)) := by
    intro v
    induction v with
    | nil => exact fun _ => .nil
    | cons m v ih =>
      intro u
      have p := ih (u ++ [m])
      rw [run_append] at p
      rw [List.length_cons,Nat.add_comm]
      exact Walk.join (.snoc .nil (turn u m)) p
  have p : Walk E (key t) w.length (key (run t w)) := path w []
  rw [start,finish _ g] at p
  exact blocked _ len p

/-- No lifting of quotient walks is needed. It suffices to project
turns on descendants of the particular target. -/
theorem exclude (M : Mirror E T) (rank : Q → Nat) {d : Nat}
    (bound : n ≤ 2*d+2)
    (pass : ∀ i, i ≤ d → ∀ j, j ≤ 1 → ¬ Hit E T rank (Shell E q i) j)
    (extra : 2*d+2 ≤ n → ¬ Hit E T rank (Next E (Shell E q d)) 0)
    (key : State → Q) (t : State) (start : key t = T q)
    (finish : ∀ s, goal s → key s = q)
    (turn : ∀ w m, E (key (run t w)) (key (step (run t w) m))) : ¬ within t n :=
  project (fun _ le => noWalk M rank (Nat.le_trans le bound) pass
    (fun h => extra (Nat.le_trans h le))) key t start finish turn

theorem excludeTwo (M : Mirror E T) (rank : Q → Nat) {d : Nat}
    (bound : n ≤ 2*d+4)
    (pass : ∀ i, i ≤ d → ∀ j, j ≤ 1 → ¬ Hit E T rank (Shell E q i) j)
    (extra : ¬ Hit E T rank (TwoNext E (Shell E q d)) 0)
    (key : State → Q) (t : State) (start : key t = T q)
    (finish : ∀ s, goal s → key s = q)
    (turn : ∀ w m, E (key (run t w)) (key (step (run t w) m))) : ¬ within t n :=
  project (fun _ le => noWalkTwo M rank (Nat.le_trans le bound) pass extra)
    key t start finish turn

end Fto.Lower.SharedShell
