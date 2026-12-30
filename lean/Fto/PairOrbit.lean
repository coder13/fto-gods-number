import Std

namespace Fto.PairOrbit

/-! A certificate for the corner projection of a pair table. The support
indices need only cover the corner components of the tails. Edge offsets
can be filtered independently after looking up a row. -/

variable {n m : Nat} {T : Type}
abbrev Entry (n : Nat) := Fin n × Fin n

def expand (f : Fin n → Fin n) (swap : Bool) (x : Entry n) : Entry n :=
  if swap then (f x.2, f x.1) else (f x.1, f x.2)

theorem expand_inj {f : Fin n → Fin n} (hf : Function.Injective f)
    (swap : Bool) : Function.Injective (expand f swap) := by
  rintro ⟨p,q⟩ ⟨r,s⟩ h
  cases swap <;> simp [expand] at h
  · exact Prod.ext (hf h.1) (hf h.2)
  · exact Prod.ext (hf h.2) (hf h.1)

def Matches (c : Fin n → T → T) (d : T → T) (x : Entry n) : Prop :=
  ∀ i, c x.1 i = d (c x.2 i)

/-- Each relative corner gets one representative and a conjugation,
optionally reversing the ordered pair. -/
structure Route (n : Nat) (T : Type) where
  src : T → T
  act : Fin n → Fin n
  sym : T → T
  swap : Bool

namespace Route
variable (r : Route n T) (c : Fin n → T → T) (d : T → T)

structure Valid : Prop where
  inj : Function.Injective r.act
  onto : Function.Surjective r.sym
  conjugate : ∀ p i, c (r.act p) (r.sym i) = r.sym (c p i)
  relative : ∀ i, if r.swap then d (r.sym (r.src i)) = r.sym i
    else d (r.sym i) = r.sym (r.src i)

theorem transport (h : r.Valid c d) {x : Entry n} (hx : Matches c r.src x) :
    Matches c d (expand r.act r.swap x) := by
  intro i
  obtain ⟨j,rfl⟩ := h.onto i
  have eq := h.relative (c x.2 j)
  cases hs : r.swap <;> simp only [expand,hs,Bool.false_eq_true,↓reduceIte,
    h.conjugate,hx j] at eq ⊢ <;> exact eq.symm

end Route

private theorem exhaustive {xs : List (Entry n)} (nd : xs.Nodup)
    (size : n*n ≤ xs.length) (x : Entry n) : x ∈ xs := by
  let all := (List.finRange n).flatMap fun p => (List.finRange n).map fun q => (p,q)
  have len : all.length = n*n := by
    simp only [all,List.length_flatMap,List.length_map,List.length_finRange,
      List.map_const',List.sum_replicate_nat]
  apply Classical.byContradiction
  intro miss
  have le := (List.nodup_cons.mpr ⟨miss,nd⟩).length_le_of_subset (l₂ := all) (by
    intro y _
    exact List.mem_flatMap.mpr ⟨y.1,List.mem_finRange _,List.mem_map.mpr
      ⟨y.2,List.mem_finRange _,rfl⟩⟩)
  rw [len,List.length_cons] at le
  omega

variable {R : Type} (c : Fin n → T → T) (d : Fin m → T → T)
    (rep : R → List (Entry n)) (key : Fin m → R) (route : Fin m → Route n T)

def row (i : Fin m) :=
  (rep (key i)).map (expand (route i).act (route i).swap)

/-- The final sum counts representative lengths with multiplicity.
No expanded row is evaluated in the census. -/
theorem complete (hc : ∀ p, Function.Surjective (c p)) (hd : Function.Injective d)
    (valid : ∀ i, (route i).Valid c (d i))
    (src : R → T → T) (link : ∀ i, (route i).src = src (key i))
    (reps : ∀ a, (rep a).Nodup ∧ ∀ x ∈ rep a, Matches c (src a) x)
    (size : n*n ≤ ((List.finRange m).map fun i => (rep (key i)).length).sum)
    (i : Fin m) (x : Entry n) (eq : Matches c (d i) x) : x ∈ row rep key route i := by
  have uniq {y : Entry n} {j k : Fin m} (a : Matches c (d j) y)
      (b : Matches c (d k) y) : j = k := by
    apply hd
    funext t
    obtain ⟨u,rfl⟩ := hc y.2 t
    exact (a u).symm.trans (b u)
  have sound (j : Fin m) (y : Entry n) (hy : y ∈ row rep key route j) :
      Matches c (d j) y := by
    obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hy
    apply Route.transport _ _ _ (valid j)
    rw [link]
    exact (reps _).2 z hz
  have nd : ((List.finRange m).flatMap (row rep key route)).Nodup := by
    apply List.pairwise_flatMap.mpr
    constructor
    · intro j _
      apply List.pairwise_map.mpr
      exact (reps _).1.imp fun ne he => ne (expand_inj (valid j).inj _ he)
    · apply (List.nodup_finRange m).imp
      rintro j k ne y hy z hz rfl
      exact ne (uniq (sound j y hy) (sound k y hz))
  obtain ⟨j,_,hj⟩ := List.mem_flatMap.mp (exhaustive nd (by
    simpa only [List.length_flatMap,row,List.length_map] using size) x)
  rwa [uniq eq (sound j x hj)]

end Fto.PairOrbit
