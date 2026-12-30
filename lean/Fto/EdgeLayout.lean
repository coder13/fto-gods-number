import Fto.Unshuffle

namespace Fto.Physical.ProductGraph.EdgeLayout
open Unshuffle

set_option maxHeartbeats 2500000

abbrev Row (n : Nat) := Fin n → Nat

/-- A witness of permutation parity, without enumerating permutations. -/
inductive Signed {n : Nat} (x : Row n) : Row n → Bool → Prop where
  | start : Signed x x false
  | next {y b} (h : Signed x y b) (i : Fin (n-1)) :
      Signed x (y ∘ swap n i) (!b)

variable {n r : Nat} {x y z : Row n} {a b : Bool}

theorem Signed.chain (h : Signed x y a) (k : Signed y z b) :
    Signed x z (a ^^ b) := by
  induction k with
  | start => simpa using h
  | @next v s _ i ih =>
    rw [show (a ^^ (!s)) = (!(a ^^ s)) by cases a <;> cases s <;> rfl]
    exact .next ih i

theorem Signed.map (h : Signed x y a) (f : Nat → Nat) :
    Signed (f ∘ x) (f ∘ y) a := by
  induction h with
  | start => exact .start
  | next _ i ih => exact .next ih i

def apply (w : List (Fin (n-1))) : Fin n → Fin n :=
  w.foldr (fun j acc => swap n j ∘ acc) id

theorem byWord (x : Row n) (w : List (Fin (n-1))) :
    Signed x (x ∘ apply w) (w.length % 2 == 1) := by
  induction w generalizing x with
  | nil => exact .start
  | cons j w ih =>
    have h := Signed.chain (Signed.next (Signed.start (x := x)) j) (ih (x ∘ swap n j))
    have e : ((j :: w).length % 2 == 1) = (true ^^ (w.length % 2 == 1)) := by
      apply Bool.eq_iff_iff.mpr
      simp
      omega
    rw [e]
    exact h

private theorem frontSwap (u : Row 3) (v : Row n) (i : Fin 2) :
    concat (u ∘ swap 3 i) v =
      concat u v ∘ swap (n+3) ⟨i.val,by omega⟩ := by
  funext j
  by_cases h : j.val = i.val
  · have h2 : i.val+1 < 3 := by omega
    simp [concat,swap,h,h2,show i.val < 3 by omega]
  by_cases g : j.val = i.val+1
  · simp [concat,swap,g,show i.val+1 < 3 by omega,show i.val < 3 by omega]
  simp [concat,swap,h,g]

private theorem tailSwap (u : Row 3) (v : Row n) (i : Fin (n-1)) :
    concat u (v ∘ swap n i) =
      concat u v ∘ swap (n+3) ⟨i.val+3,by omega⟩ := by
  funext j
  by_cases h : j.val = i.val+3
  · simp [concat,swap,h,show ¬i.val+3 < 3 by omega,show ¬i.val+3+1 < 3 by omega]
  by_cases g : j.val = i.val+3+1
  · simp [concat,swap,g,show ¬i.val+3 < 3 by omega,show ¬i.val+3+1 < 3 by omega]
  by_cases z : j.val < 3
  · simp [concat,swap,h,g,z]
  · have p : j.val-3 ≠ i.val := by omega
    have q : j.val-3 ≠ i.val+1 := by omega
    simp [concat,swap,h,g,z,p,q]

theorem Signed.join {u v : Row 3} (h : Signed u v a) (k : Signed x y b) :
    Signed (concat u x) (concat v y) (a ^^ b) := by
  have left : Signed (concat u x) (concat v x) a := by
    induction h with
    | start => exact .start
    | next _ i ih =>
      rw [frontSwap]
      exact .next ih _
  have right : Signed (concat v x) (concat v y) b := by
    induction k with
    | start => exact .start
    | next _ i ih =>
      rw [tailSwap]
      exact .next ih _
  exact left.chain right

structure Layout (n : Nat) (A : Type) where
  flat : Row n
  draw : A → Row n
  sign : A → Bool
  base : ∃ i, draw i = flat ∧ sign i = false
  step : ∀ i (k : Fin (n-1)), ∃ j, draw j = draw i ∘ swap n k ∧ sign j = (!sign i)
  reach : ∀ i, Signed flat (draw i) (sign i)

variable {A B : Type}

theorem Layout.close (L : Layout n A) (h : Signed L.flat x a) :
    ∃ i, L.draw i = x ∧ L.sign i = a := by
  induction h with
  | start => exact L.base
  | next _ k ih =>
    obtain ⟨i,rfl,rfl⟩ := ih
    exact L.step i k

theorem Layout.optional (L : Layout n A) (i : A) (k : Option (Fin (n-1))) :
    ∃ j, L.draw j = L.draw i ∘ optSwap n k ∧ L.sign j = (L.sign i ^^ k.isSome) := by
  cases k with
  | none => exact ⟨i,rfl,by simp⟩
  | some k => simpa [optSwap] using L.step i k

private theorem shuffleReach (L : Layer n r) (d : Fin r) (u : Row 3) (v : Row n) :
    Signed (concat u v) (L.shuffle d u v) (L.sign d) := by
  by_cases h : d.val = 0
  · obtain ⟨s,t⟩ := L.base d h
    rw [s,show L.shuffle d u v = concat u v from funext (fun j => congrArg (concat u v) (t j))]
    exact .start
  obtain ⟨d',j,lt,s,t⟩ := L.down d h
  rw [s,show L.shuffle d u v = L.shuffle d' u v ∘ swap (n+3) j from
    funext (fun k => congrArg (concat u v) (t k))]
  exact .next (shuffleReach L d' u v) _
termination_by d.val

private theorem parity (x y z u v q : Bool) (h : (q ^^ u ^^ v) = (!z)) :
    (((x ^^ u) ^^ (y ^^ v)) ^^ q) = (!(x ^^ y ^^ z)) := by
  cases x <;> cases y <;> cases z <;> cases u <;> cases v <;> cases q <;>
    first | rfl | contradiction

def put (L : Layer n r) (nr : 0 < r) (H : Layout 3 A) (T : Layout n B) :
    Layout (n+3) (Fin r × A × B) where
  flat := concat H.flat T.flat
  draw c := L.shuffle c.1 (H.draw c.2.1) (T.draw c.2.2)
  sign c := H.sign c.2.1 ^^ T.sign c.2.2 ^^ L.sign c.1
  base := by
    obtain ⟨i,hi,si⟩ := H.base
    obtain ⟨j,hj,sj⟩ := T.base
    obtain ⟨s,t⟩ := L.base ⟨0,nr⟩ rfl
    refine ⟨(⟨0,nr⟩,i,j),?_,?_⟩
    · funext k
      simp only [Layer.shuffle,Function.comp_apply,hi,hj,t]
    · simp only [si,sj,s]
      rfl
  step := by
    rintro ⟨d,i,j⟩ k
    obtain ⟨b,u,v,h,t⟩ := L.push d k
    obtain ⟨i',he,hs⟩ := H.optional i u
    obtain ⟨j',te,ts⟩ := T.optional j v
    refine ⟨(b,i',j'),?_,?_⟩
    · simp only [t,he,te]
    · simp only [hs,ts]
      exact parity _ _ _ _ _ _ h
  reach c := ((H.reach c.2.1).join (T.reach c.2.2)).chain (shuffleReach L c.1 _ _)

abbrev Choice3 := Bool × Fin 3

def tri (c : Choice3) (i : Fin 3) := (if c.1 then -i else i) + c.2

def witness (b : Bool) (i : Fin 3) : List (Fin 2) :=
  let cyc : List (Fin 2) := if i = 0 then [] else if i = 1 then [0,1] else [1,0]
  if b then cyc ++ [1] else cyc

def triple (p : Row 3) : Layout 3 Choice3 where
  flat := p
  draw c := p ∘ tri c
  sign := Prod.fst
  base := ⟨(false,0),funext (by intro i; simp [tri]),rfl⟩
  step := by
    have perm : ∀ b s (k : Fin 2), ∃ t, ∀ i,
        tri (!b,t) i = tri (b,s) (swap 3 k i) := by decide +kernel
    rintro ⟨b,s⟩ k
    obtain ⟨t,e⟩ := perm b s k
    exact ⟨(!b,t),funext fun i => congrArg p (e i),rfl⟩
  reach := by
    have verified : ∀ b i, ((witness b i).length % 2 == 1) = b ∧
        ∀ j, apply (n := 3) (witness b i) j = tri (b,i) j := by decide +kernel
    rintro ⟨b,i⟩
    have h := byWord p (witness b i)
    rw [(verified b i).1,funext (verified b i).2] at h
    exact h

end Fto.Physical.ProductGraph.EdgeLayout
