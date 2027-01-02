import Std

/-! Count one face class, allowing the other class for free.
The finite FTO action checks and distances remain external inputs. -/
namespace Fto.Lower.GlobalCheckerDemand
variable {X Y H M : Type}

/-- Exactly one counted turn. Its effect on the second row depends
on a freely chosen corner action h. Each turn has the same image. -/
theorem separate (ring : X → M → X → Prop) (row : Y → M → H → Y → Prop)
    (cycle : Y → Y → Prop) (uniform : ∀ y m z, (∃ h, row y m h z) ↔ cycle y z)
    (x x' : X) (y y' : Y) :
    (∃ m h, ring x m x' ∧ row y m h y') ↔ (∃ m, ring x m x') ∧ cycle y y' := by
  constructor
  · rintro ⟨m,h,r,c⟩
    exact ⟨⟨m,r⟩,(uniform y m y').mp ⟨h,c⟩⟩
  · rintro ⟨⟨m,r⟩,c⟩
    obtain ⟨h,t⟩ := (uniform y m y').mpr c
    exact ⟨m,h,r,t⟩

def walk (e : X → X → Prop) (home : X) : Nat → X → Prop
  | 0,x => x = home
  | n+1,x => ∃ z, e x z ∧ walk e home n z

def together (a : X → X → Prop) (b : Y → Y → Prop) (x z : X × Y) :=
  a x.1 z.1 ∧ b x.2 z.2

theorem sync (a : X → X → Prop) (b : Y → Y → Prop) (u : X) (v : Y)
    (n : Nat) (x : X) (y : Y) :
    walk (together a b) (u,v) n (x,y) ↔ walk a u n x ∧ walk b v n y := by
  induction n generalizing x y with
  | zero => simp [walk]
  | succ n ih =>
    rw [walk,walk,walk]
    constructor
    · rintro ⟨⟨p,q⟩,⟨h,k⟩,w⟩
      obtain ⟨s,t⟩ := (ih p q).mp w
      exact ⟨⟨p,h,s⟩,⟨q,k,t⟩⟩
    · rintro ⟨⟨p,h,s⟩,⟨q,k,t⟩⟩
      exact ⟨(p,q),⟨h,k⟩,(ih p q).mpr ⟨s,t⟩⟩

structure Labels (e : X → X → Prop) (home : X) (d : X → Nat) : Prop where
  zero : ∀ x, d x = 0 ↔ x = home
  slope : ∀ x z, e x z → d x ≤ d z + 1
  down : ∀ x, d x ≠ 0 → ∃ z, e x z ∧ d x = d z + 1

variable {a : X → X → Prop} {b : Y → Y → Prop} {u : X} {v : Y}
    {d : X → Nat} {f : Y → Nat}

theorem Labels.bound (l : Labels a u d) (n : Nat) (x : X)
    (w : walk a u n x) : d x ≤ n := by
  induction n generalizing x with
  | zero =>
    rw [walk] at w
    exact Nat.le_of_eq ((l.zero x).mpr w)
  | succ n ih =>
    rw [walk] at w
    obtain ⟨p,h,s⟩ := w
    exact Nat.le_trans (l.slope x p h) (Nat.succ_le_succ (ih p s))

theorem Labels.path (l : Labels a u d) (x : X) : walk a u (d x) x := by
  suffices ∀ n x, d x = n → walk a u n x from this (d x) x rfl
  intro n
  induction n with
  | zero =>
    intro z h
    rw [walk]
    exact (l.zero z).mp h
  | succ n ih =>
    intro z h
    obtain ⟨q,t,k⟩ := l.down z (by omega)
    rw [walk]
    exact ⟨q,t,ih q (by omega)⟩

/-- On the centre row a self-loop at home pads any walk. -/
theorem pad (loop : a u u) (x : X) (m n : Nat) (le : m ≤ n)
    (w : walk a u m x) : walk a u n x := by
  induction n generalizing m x with
  | zero =>
    have : m = 0 := by omega
    subst m
    exact w
  | succ n ih =>
    cases m with
    | zero =>
      rw [walk] at w
      subst x
      rw [walk]
      exact ⟨u,loop,ih u 0 (by omega) (by simp [walk])⟩
    | succ m =>
      rw [walk] at w
      obtain ⟨p,h,k⟩ := w
      rw [walk]
      exact ⟨p,h,ih p m (by omega) k⟩

/-- Replace a counted turn by its inverse twice. -/
theorem expand (split : ∀ p q, a p q → ∃ t, a p t ∧ a t q)
    (x : X) (m n : Nat) (pos : 0 < m) (le : m ≤ n)
    (w : walk a u m x) : walk a u n x := by
  induction n with
  | zero => omega
  | succ n ih =>
    by_cases equal : m = n+1
    · rwa [← equal]
    have short := ih (by omega)
    cases n with
    | zero => omega
    | succ n =>
      rw [walk] at short
      obtain ⟨q,k,r⟩ := short
      obtain ⟨t,s,h⟩ := split x q k
      rw [walk]
      refine ⟨t,s,?_⟩
      rw [walk]
      exact ⟨q,h,r⟩

/-- The free edge orbit has no one-counted-turn return. -/
def need (i j : Nat) := if i = 0 ∧ j = 1 then 2 else max i j

theorem exactDemand (l : Labels a u d) (r : Labels b v f)
    (split : ∀ p q, a p q → ∃ t, a p t ∧ a t q)
    (back : walk a u 2 u) (noOne : ¬ walk a u 1 u) (loop : b v v)
    (x : X) (y : Y) :
    walk (together a b) (u,v) (need (d x) (f y)) (x,y) ∧
    ∀ n, walk (together a b) (u,v) n (x,y) → need (d x) (f y) ≤ n := by
  constructor
  · apply (sync a b u v _ x y).mpr
    constructor
    · by_cases h : d x = 0
      · have e := (l.zero x).mp h
        rw [h,e]
        by_cases t : f y = 0
        · simp [need,t,walk]
        exact expand split u 2 _ (by decide) (by unfold need; split <;> omega) back
      · exact expand split x (d x) _ (by omega) (by unfold need; split <;> omega) (l.path x)
    · exact pad loop y (f y) _ (by unfold need; split <;> omega) (r.path y)
  · intro n w
    obtain ⟨h,k⟩ := (sync a b u v n x y).mp w
    have s := l.bound n x h
    have t := r.bound n y k
    unfold need
    split
    · rename_i z
      have neq : n ≠ 1 := by
        intro eq
        rw [eq,(l.zero x).mp z.1] at h
        exact noOne h
      omega
    · omega

theorem ceiling (i j k t : Nat) (hi : i ≤ 8) (hj : j ≤ 6) (hk : k ≤ 8) (ht : t ≤ 6)
    (disjoint : (i = 8 → k ≤ 6) ∧ (k = 8 → i ≤ 6)) :
    need i j + need k t ≤ 14 := by
  unfold need
  split <;> split <;> omega

/-- Traversing a path of exactly the lower bound forces a descent at
every step. The labels need only be admissible by the edge inequalities. -/
theorem downhill (h : X → Nat) (home : h u = 0)
    (slope : ∀ x y, a x y → h x ≤ h y + 1)
    (x : X) (n : Nat) (w : walk a u n x) :
    h x ≤ n ∧ (h x = n →
      walk (fun p q => a p q ∧ h p = h q + 1) u n x) := by
  induction n generalizing x with
  | zero =>
    rw [walk] at w
    subst x
    simp [walk,home]
  | succ n ih =>
    rw [walk] at w
    obtain ⟨p,e,t⟩ := w
    obtain ⟨l,r⟩ := ih p t
    have b := slope x p e
    refine ⟨by omega,fun d => ?_⟩
    rw [walk]
    exact ⟨p,⟨e,by omega⟩,r (by omega)⟩

/-- At a common edge and prefix, let f and g give the two residual
costs on their respective centre rows. One inequality per possible
split suffices. This is valid even for a positive slack budget. -/
theorem rectangles (f : X → Nat) (g : Y → Nat) (x : X) (y : Y) (budget : Nat) :
    f x + g y ≤ budget ↔ ∃ k ≤ budget, f x ≤ k ∧ g y ≤ budget - k := by
  constructor
  · intro h
    exact ⟨f x,by omega,Nat.le_refl _,by omega⟩
  · rintro ⟨k,h,b,c⟩
    omega

theorem chargedStep (x y z : Nat) :
    x + z = y + z + 1 ↔ x = y + 1 := by omega

def ring := [972,209952,36137988,5778464184,831765529116,46687563694764,
  40994313842916,37797192,2916]
def relative := [1,192,10206,114261,200555,43188,1197]
def tally (level : Nat) :=
  (ring.zipIdx.map fun x => (relative.zipIdx.map fun y =>
    if need x.2 y.2 = level then x.1*y.1*960 else 0).sum).sum

set_option maxHeartbeats 6000000 in
set_option maxRecDepth 8192 in
theorem census :
    (List.range 9).map tally =
      [933120,38899906560,362833741612800,695516743883013120,260802063736251091200,
       16546571469755129998080,14600050554003853317120,13411048476672000,1034643456000] ∧
    ((List.range 9).map tally).sum = 31408133379194880000000 ∧
    546686288640 * 69 = 3274423083 * 11520 ∧
    17293455360 + 2*(487957167360 + 3274423083) = 999756636246 ∧
    30522 + 1428 + 146 + 14 + 1 = 32111 ∧ 32111 - (14 + 1) = 32096 ∧
    17293455360 - 2*48 = 17293455264 ∧ 32111 - 2 = 32109 := by decide +kernel

#print axioms exactDemand
#print axioms downhill
#print axioms rectangles
#print axioms ceiling
#print axioms census
end Fto.Lower.GlobalCheckerDemand
