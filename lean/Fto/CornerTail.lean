import Fto.TerminalLoad

namespace Fto.CornerTail
open TerminalLoad

/- Each list entry counts corners of one fixed configuration of the edges
and the two sets of centres. Transport can reorder the configurations, omit
those excluded by the opposite side, and reduce their corner counts. -/
def excess (t : Nat) (xs : List Nat) : Nat := (xs.map fun x => x - t).sum

theorem clip (xs : List Nat) (t : Nat) : xs.sum ≤ t * xs.length + excess t xs := by
  induction xs with
  | nil => simp [excess]
  | cons x xs ih =>
    simp only [List.sum_cons, List.length_cons, Nat.mul_succ, excess, List.map_cons] at *
    omega

inductive Fits : List Nat → List Nat → Prop
  | empty : Fits [] []
  | skip {xs ys n} : Fits xs ys → Fits xs (n :: ys)
  | take {xs ys n m} : n ≤ m → Fits xs ys → Fits (n :: xs) (m :: ys)

theorem Fits.mono {xs ys : List Nat} (h : Fits xs ys) (t : Nat) :
    excess t xs ≤ excess t ys := by
  induction h with
  | empty => exact Nat.le_refl _
  | skip _ ih =>
    simp only [excess, List.map_cons, List.sum_cons] at *
    omega
  | take _ _ ih =>
    simp only [excess, List.map_cons, List.sum_cons] at *
    omega

def Transport (xs ys : List Nat) : Prop := ∃ zs, zs.Perm ys ∧ Fits xs zs

private theorem permSum {xs ys : List Nat} (p : xs.Perm ys) : xs.sum = ys.sum := by
  induction p with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap _ _ _ => simp [Nat.add_left_comm]
  | trans _ _ a b => exact a.trans b

theorem Transport.mono {xs ys} (h : Transport xs ys) (t : Nat) :
    excess t xs ≤ excess t ys := by
  obtain ⟨zs,p,f⟩ := h
  have he : excess t zs = excess t ys := permSum (p.map (fun x => x-t))
  exact Nat.le_trans (f.mono t) (Nat.le_of_eq he)

-- A cap on every terminal base also gives a cap on every source base.
theorem Transport.cap {xs ys} (h : Transport xs ys) {k : Nat}
    (bound : ∀ y ∈ ys, y ≤ k) : ∀ x ∈ xs, x ≤ k := by
  obtain ⟨zs,p,f⟩ := h
  have b : ∀ z ∈ zs, z ≤ k := fun z hz => bound z (p.mem_iff.mp hz)
  clear p bound
  induction f with
  | empty => simp
  | skip _ ih => exact ih fun z hz => b z (List.mem_cons_of_mem _ hz)
  | @take _ _ n m nm _ ih =>
    intro x hx
    rcases List.mem_cons.mp hx with rfl | tail
    · exact Nat.le_trans nm (b m (by simp))
    · exact ih (fun z hz => b z (List.mem_cons_of_mem _ hz)) x tail

-- The two census constraints are explicit inputs. Population counts all
-- starts eligible for this charge. A start contributes 288 copies for the
-- projection action and 12 spatial frames per fixed-corner position.
structure Bucket (p q population : Nat) where
  starts : List Nat
  targets : List (Fin 27)
  routes : Nat → List (Fin 27)
  src : Nat → List Nat
  dst : Fin 27 → List Nat
  capacity : ∀ u : Fin 27 → Bool,
    q * starts.countP (fun x => (routes x).all u) ≤ p * targets.countP u
  transport : ∀ x ∈ starts, ∀ j ∈ routes x, Transport (src x) (dst j)
  size : 11520 * (starts.map (fun x => (src x).length)).sum ≤ 3456 * population

variable {p q n : Nat}
def Bucket.load (a : Bucket p q n) : Nat := (a.starts.map fun x => (a.src x).sum).sum

def Bucket.tail (a : Bucket p q n) (t h : Nat) :=
  (a.targets.map fun j => excess t (a.dst j)).sum ≤ 3456 * h

private theorem clipAll (xs : List Nat) (src : Nat → List Nat) (t : Nat) :
    (xs.map (fun x => (src x).sum)).sum ≤
      t * (xs.map (fun x => (src x).length)).sum +
      (xs.map (fun x => excess t (src x))).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons, Nat.mul_add]
    have := clip (src x) t
    omega

theorem Bucket.limit (a : Bucket p q n) {t h} (tail : a.tail t h) :
    q * 11520 * a.load ≤ 3456 * (q * t * n + p * 11520 * h) := by
  let l : Layer p q h := {
    starts := a.starts
    targets := a.targets
    routes := a.routes
    source := fun x => excess t (a.src x)
    dest := fun j => excess t (a.dst j)
    census := a.capacity
    transport := fun x hx j hj => (a.transport x hx j hj).mono t
    finish := tail
  }
  have cl : a.load ≤ t * (a.starts.map fun x => (a.src x).length).sum + l.load :=
    clipAll a.starts a.src t
  have ca := Nat.mul_le_mul_left (q*t) a.size
  have cb := Nat.mul_le_mul_left 11520 l.limit
  apply Nat.le_trans (Nat.mul_le_mul_left (q*11520) cl)
  simp only [Nat.mul_add]
  apply Nat.le_trans _ (Nat.le_of_eq (by
    show q*t*(3456*n) + 11520*(p*(3456*h)) = _
    simp only [Nat.mul_left_comm, Nat.mul_comm, Nat.mul_assoc]))
  apply Nat.add_le_add
  · simpa only [Nat.mul_left_comm, Nat.mul_comm, Nat.mul_assoc] using ca
  · simpa only [Nat.mul_left_comm, Nat.mul_comm, Nat.mul_assoc] using cb

/-- When no balanced assignment of entrances is available, use only
the uniform bound for each base. The same scale applies as in Bucket. -/
structure Band (population cap : Nat) where
  bases : List Nat
  bound : ∀ x ∈ bases, x ≤ cap
  size : 11520 * bases.length ≤ 3456 * population

def Band.load {k} (a : Band n k) := a.bases.sum

theorem Band.limit {k} (a : Band n k) : 11520 * a.load ≤ k * (3456 * n) := by
  have h : a.load ≤ k * a.bases.length := by
    have aux : ∀ xs : List Nat, (∀ x ∈ xs, x ≤ k) → xs.sum ≤ k * xs.length := by
      intro xs
      induction xs with
      | nil => simp
      | cons x xs ih =>
        intro b
        have := ih (fun y hy => b y (List.mem_cons_of_mem x hy))
        have := b x (by simp)
        simp only [List.sum_cons, List.length_cons, Nat.mul_succ]
        omega
    exact aux _ a.bound
  apply Nat.le_trans (Nat.mul_le_mul_left 11520 h)
  rw [Nat.mul_left_comm]
  exact Nat.mul_le_mul_left _ a.size

-- If each side has a class, charge a tie once. An unequal pair is
-- charged to its earlier class with multiplicity two, by side symmetry.
theorem priority {aa ab ac ad ba bb bc bd ca cb cc cd da db dc dd : Nat}
    (ab' : ab = ba) (ac' : ac = ca) (ad' : ad = da)
    (bc' : bc = cb) (bd' : bd = db) (cd' : cd = dc) (rare : dd = 0) :
    aa + ab + ac + ad + (ba + bb + bc + bd) + (ca + cb + cc + cd) + (da + db + dc + dd) =
      (aa + ab + ac + ad) + (ab + ac + ad) + (bb + bc + bd) + (bc + bd) + (cc + cd) + cd := by
  omega

end Fto.CornerTail

#print axioms Fto.CornerTail.Bucket.limit
#print axioms Fto.CornerTail.Band.limit
#print axioms Fto.CornerTail.Transport.cap
#print axioms Fto.CornerTail.priority
