import Fto.Lower.GlobalFrontierOverlap

/-! Counting distinct outputs with two checkerboard ends. The group
tables and row counts are native inputs. These lemmas justify the
reindexing, the union operation and the weight lower bound. -/
namespace Fto.Lower.GlobalCheckerCells
open GlobalFrontierOverlap

variable {G A I X : Type}

/-- Right multiplication in the corner group. The two actions are on
the first centre colours and on the sites of the other checkerboard. -/
structure Data (G A I : Type) where
  mul : G → G → G
  inv : G → G
  app : A → G → A
  site : G → I → I
  assoc : ∀ x y z, mul (mul x y) z = mul x (mul y z)
  cancel : ∀ x y, mul x (mul (inv x) y) = y
  undo : ∀ x y, mul (mul x y) (inv y) = x
  invert : ∀ x y, inv (mul x y) = mul (inv y) (inv x)
  twice : ∀ x, inv (inv x) = x
  right : ∀ a x y, app (app a x) y = app a (mul x y)
  reverse : ∀ a x, app (app a x) (inv x) = a
  compose : ∀ x y, site (mul x y) = site x ∘ site y

variable (d : Data G A I) (w : A) (b : I → Nat)

def first (z : G) := d.app w (d.inv z)
def second (z : G) (p : I → I) := b ∘ d.site z ∘ p

/-- An original middle with first component w h has the same key
after writing its left corner as z h and moving h to the right. -/
theorem reindex (h z : G) (v : I → I) :
    (d.app (d.app w h) (d.inv (d.mul z h)), second d b (d.mul z h) v) =
      (first d w z, second d b z (d.site h ∘ v)) := by
  simp only [second,first,d.invert,d.compose,← d.right,d.reverse]
  rfl

/-- The whole fibre of one normalized first colour row is exactly
a right coset of the stabilizer of w. -/
theorem coset (z t : G) :
    first d w t = first d w z ↔ ∃ s, d.app w s = w ∧ t = d.mul z s := by
  constructor
  · intro h
    refine ⟨d.mul (d.inv z) t,?_,(d.cancel z t).symm⟩
    unfold first at h
    rw [← d.right,← h]
    simpa only [d.twice] using d.reverse w (d.inv t)
  · rintro ⟨s,hs,rfl⟩
    have hi : d.app w (d.inv s) = w := by
      have := d.reverse w s
      rwa [hs] at this
    rw [first,first,d.invert,← d.right,hi]

/-- The actual set of second rows at the fixed first row of z.
The predicate for middles can impose any cumulative length cutoff. -/
def cell (z : G) (active : X → Prop) (p : X → I → I) (y : I → Nat) :=
  ∃ m t, active m ∧ first d w t = first d w z ∧ second d b t (p m) = y

theorem union_iff (z : G) (active : X → Prop) (p : X → I → I) (y : I → Nat) :
    cell d w b z active p y ↔
    ∃ m s, active m ∧ d.app w s = w ∧ second d b z (d.site s ∘ p m) = y := by
  constructor
  · rintro ⟨m,t,hm,ht,rfl⟩
    obtain ⟨s,hs,rfl⟩ := (coset d w z t).mp ht
    refine ⟨m,s,hm,hs,?_⟩
    rw [second,second,d.compose]
    rfl
  · rintro ⟨m,s,hm,hs,rfl⟩
    refine ⟨m,d.mul z s,hm,(coset d w z _).mpr ⟨s,hs,rfl⟩,?_⟩
    rw [second,second,d.compose]
    rfl

/-- Relabelling the starting B row transports every cell and every
length cutoff by the same map. An inverse restores the original row. -/
theorem rename_iff (z t : G) (active : X → Prop) (p : X → I → I)
    (rho back : Nat → Nat) (undo : ∀ i, back (rho i) = i)
    (relation : b ∘ d.site t = rho ∘ b ∘ d.site z) (y : I → Nat) :
    cell d w b t active p (rho ∘ y) ↔ cell d w b z active p y := by
  rw [union_iff,union_iff]
  have same (r : I → I) : second d b t r = rho ∘ second d b z r := by
    funext i
    exact congrFun relation (r i)
  constructor
  · rintro ⟨m,s,hm,hs,h⟩
    refine ⟨m,s,hm,hs,?_⟩
    rw [same] at h
    funext i
    simpa only [Function.comp_apply,undo] using congrArg back (congrFun h i)
  · rintro ⟨m,s,hm,hs,h⟩
    exact ⟨m,s,hm,hs,(same _).trans (congrArg (fun f => rho ∘ f) h)⟩

/-- Charge T units per first appearance. Subtract all deficits below
T, including those on copies whose output had already appeared. -/
theorem price (xs : List X) (weight : X → Nat) (take : X → Bool) (T : Nat) :
    total xs (fun i => if take i then T else 0) ≤
      total xs (fun i => if take i then weight i else 0) +
      total xs (fun i => T - weight i) := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    simp only [total,List.map_cons,List.sum_cons] at *
    cases take x <;> simp only [Bool.false_eq_true,ite_false,ite_true] <;> omega

/-- Once a unique key is chosen, all its checked outer assignments
contribute distinct positions. This also applies across different
budget levels if each key is retained at its first level only. -/
theorem disjoint {K R S : Type} (output : K → R → S) (valid : K → R → Prop)
    (readKey : S → K) (readRow : K → S → R)
    (hk : ∀ k r, valid k r → readKey (output k r) = k)
    (hr : ∀ k r, valid k r → readRow k (output k r) = r)
    {k l : K} {r s : R} (h : valid k r) (g : valid l s)
    (eq : output k r = output l s) : k = l ∧ r = s := by
  have kl := (hk k r h).symm.trans ((congrArg readKey eq).trans (hk l s g))
  subst l
  exact ⟨rfl,(hr k r h).symm.trans ((congrArg (readRow k) eq).trans (hr k s g))⟩

/-- One line of the external evidence. The budget histogram and
distinct key census still need native computation. -/
structure Line where
  middles : Nat
  keys : Nat
  cutoff : Nat
  deficit : Nat

def bound (r : Line) := r.keys * r.cutoff - r.middles * r.deficit

def lines : List Line := [
  ⟨1,11520,75582720,0⟩,
  ⟨0,0,75582720,0⟩,
  ⟨48,552960,75582720,1024⟩,
  ⟨576,6587136,75582720,158272⟩,
  ⟨7092,80352720,75582560,15000497⟩,
  ⟨86616,974880960,75566250,676114969⟩,
  ⟨1086264,12224761632,74449954,17918067999⟩,
  ⟨13884059,155946789108,64012189,58619784773⟩,
  ⟨177038067,1954697907648,36688408,48473955604⟩]

structure Occurrences (X : Type) where
  xs : List X
  weight : X → Nat
  take : X → Bool

def matchesLine (r : Line) (o : Occurrences X) : Prop :=
  total o.xs (fun i => if o.take i then r.cutoff else 0) = r.keys * r.cutoff ∧
  total o.xs (fun i => r.cutoff - o.weight i) = r.middles * r.deficit

def paid (o : Occurrences X) :=
  total o.xs (fun i => if o.take i then o.weight i else 0)

/-- If the measured key counts and shortfalls hold, and all paid
positions are distinct, their total implies this many short starts. -/
theorem priced (rows : List Line) (book : Line → Occurrences X) (population : Nat)
    (counts : ∀ r ∈ rows, matchesLine r (book r))
    (distinct : total rows (fun r => paid (book r)) ≤ population) :
    total rows bound ≤ population := by
  refine Nat.le_trans ?_ distinct
  have add (ls : List Line) (inside : ∀ r ∈ ls, r ∈ rows) :
      total ls bound ≤ total ls (fun r => paid (book r)) := by
    induction ls with
    | nil => exact Nat.le_refl _
    | cons r ls ih =>
      have step : bound r ≤ paid (book r) := by
        obtain ⟨h1,h2⟩ := counts r (inside r (by simp))
        have h := price (book r).xs (book r).weight (book r).take r.cutoff
        rw [h1,h2] at h
        unfold bound paid
        omega
      exact Nat.add_le_add step (ih (fun a ha => inside a (by simp [ha])))
  exact add rows (fun _ h => h)

theorem eight (book : Line → Occurrences X) (population : Nat)
    (counts : ∀ r ∈ lines, matchesLine r (book r))
    (distinct : total lines (fun r => paid (book r)) ≤ population) :
    73272526161840415181 ≤ population := by
  have cert : total lines bound = 73272526161840415181 := by decide +kernel
  rw [← cert]
  exact priced lines book population counts distinct

#print axioms eight
#print axioms reindex
#print axioms union_iff
#print axioms rename_iff
#print axioms price
#print axioms disjoint
end Fto.Lower.GlobalCheckerCells
