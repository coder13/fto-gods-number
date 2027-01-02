import Fto.Lower.Orbit

/-!
Two independently generated covers. One starts at arbitrary candidates,
the other at the solved frames. Rows may be repeated or spurious, and no
individual row needs a shortest-path certificate. A row at depth i only
needs links to layers i-1, i or i+1. The separation test covers the unions,
not just the last layers.

For an extra middle turn only the two last layers need new probes. This
does not use the twist, a reversal symmetry of the target, or any pruning
of the sixteen middle moves.
-/
namespace Fto.Lower.TwoFronts
open Orbit

abbrev Rows := Nat → State → Prop

/-- The union through radius d. -/
def Seen (L : Rows) (d : Nat) (x : State) := ∃ i, i ≤ d ∧ L i x

/-- An implementation can look only at the three adjacent buckets. -/
structure Cover (L : Rows) (d : Nat) : Prop where
  links : ∀ i, i < d → ∀ x, L i x → ∀ m, ∃ y,
    Related (step x m) y ∧ (L (i-1) y ∨ L i y ∨ L (i+1) y)

/-- The actual starts need only be represented up to symmetry. -/
def Root (L : Rows) (s : State) := ∃ x, L 0 x ∧ Related s x

def Goals (L : Rows) := ∀ r, Root L (frame r)

theorem liftMove {x y : State} (h : Related x y) (m : Move) :
    ∃ n, Related (step x m) (step y n) := by
  unfold Related at h
  induction h with
  | start e => subst_vars; exact ⟨m,.start rfl⟩
  | change k _ ih =>
    obtain ⟨n,hn⟩ := ih
    refine ⟨mv k n,?_⟩
    rw [← show act k (step _ n) = step (act k _) (mv k n) from equiv k _ [n]]
    exact .change k hn

variable {L R : Rows} {a b i : Nat} {s x y : State}

theorem Cover.child (c : Cover L a) (lt : i < a) (hx : L i x)
    (rx : Related s x) (m : Move) :
    ∃ j, j ≤ i+1 ∧ ∃ y, L j y ∧ Related (step s m) y := by
  obtain ⟨n,hn⟩ := liftMove rx m
  obtain ⟨z,hz,h⟩ := c.links i lt x hx n
  have r := connect hn hz
  rcases h with h | h | h
  · exact ⟨i-1,by omega,z,h,r⟩
  · exact ⟨i,by omega,z,h,r⟩
  · exact ⟨i+1,by omega,z,h,r⟩

theorem Cover.walk (c : Cover L a) (hx : L i x) (rx : Related s x)
    {w : List Move} (l : i + w.length ≤ a) :
    ∃ y, Seen L a y ∧ Related (run s w) y := by
  induction w generalizing s x i with
  | nil => exact ⟨x,⟨i,l,hx⟩,rx⟩
  | cons m w ih =>
    simp only [List.length_cons] at l
    obtain ⟨j,hj,z,hz,rz⟩ := c.child (by omega) hx rx m
    exact ih hz rz (by omega)

theorem Cover.forward (c : Cover L a) (root : Root L s) {w : List Move}
    (l : w.length ≤ a) : ∃ x, Seen L a x ∧ Related (run s w) x := by
  obtain ⟨z,hz,rz⟩ := root
  exact c.walk hz rz (by simpa using l)

theorem Cover.backward (c : Cover R b) (roots : Goals R) (h : within s b) :
    ∃ y, Seen R b y ∧ Related s y := by
  obtain ⟨w,l,r,e⟩ := h
  rw [(run_eq _ _ _).mp e]
  exact c.forward (roots r) (by rw [undo_length]; exact l)

/-- A shared represented state need not have the same transporter, or even
the same representative, on the two sides. -/
def Overlap (x y : State) := ∃ t, Related t x ∧ Related t y

def Apart (L R : Rows) (a b : Nat) :=
  ∀ x, Seen L a x → ∀ y, Seen R b y → ¬ Overlap x y

/-- No injectivity requirement. Collisions can make the premise fail but
cannot prove an incorrect exclusion. -/
theorem Overlap.sameKey {K : Type} (h : Overlap x y) (key : State → K)
    (stable : ∀ g t, key (act g t) = key t) : key x = key y := by
  have eq : ∀ u v, Related u v → key v = key u := by
    intro u v rel
    unfold Related at rel
    induction rel with
    | start e => exact congrArg key e
    | change k _ ih => exact (stable k _).trans ih
  obtain ⟨t,tx,ty⟩ := h
  exact (eq t x tx).trans (eq t y ty).symm

theorem byKey {K : Type} (key : State → K)
    (stable : ∀ g t, key (act g t) = key t)
    (miss : ∀ x, Seen L a x → ∀ y, Seen R b y → key x ≠ key y) :
    Apart L R a b :=
  fun _ hx _ hy h => miss _ hx _ hy (h.sameKey key stable)

private theorem cut (c : Cover L a) (root : Root L s) (h : within s (a+b)) :
    ∃ t x, Seen L a x ∧ Related t x ∧ within t b := by
  obtain ⟨w,l,g⟩ := h
  obtain ⟨u,hu,ru⟩ := c.forward root (w := w.take a) (by rw [List.length_take]; omega)
  exact ⟨_,u,hu,ru,w.drop a,by rw [List.length_drop]; omega,
    by rw [← run_append,List.take_append_drop]; exact g⟩

theorem exclude (left : Cover L a) (right : Cover R b)
    (root : Root L s) (goals : Goals R) (apart : Apart L R a b) :
    ¬ within s (a+b) := by
  intro h
  obtain ⟨t,u,hu,ru,hit⟩ := cut left root h
  obtain ⟨v,hv,rv⟩ := right.backward goals hit
  exact apart _ hu _ hv ⟨t,ru,rv⟩

/-- Test every middle move from the last left layer against only the last
right layer. A meeting at an earlier layer would already violate Apart. -/
def NoBridge (L R : Rows) (a b : Nat) :=
  ∀ x, L a x → ∀ m, ∀ y, R b y → ¬ Overlap (step x m) y

theorem exclude_one (left : Cover L a) (right : Cover R b)
    (root : Root L s) (goals : Goals R) (apart : Apart L R a b)
    (miss : NoBridge L R a b) : ¬ within s (a+b+1) := by
  rw [Nat.add_assoc]
  intro h
  obtain ⟨t,u,⟨i,hi,hu⟩,ru,w,l,g⟩ := cut left root h
  cases w with
  | nil =>
    obtain ⟨v,hv,rv⟩ := right.backward goals (s := t) ⟨[],Nat.zero_le _,g⟩
    exact apart u ⟨i,hi,hu⟩ v hv ⟨t,ru,rv⟩
  | cons m w =>
    obtain ⟨v,⟨j,hj,hv⟩,rv⟩ := right.backward goals (s := step t m)
      ⟨w,Nat.le_of_succ_le_succ l,g⟩
    rcases Nat.lt_or_eq_of_le hi with ilt | rfl
    · obtain ⟨k,hk,z,hz,rz⟩ := left.child ilt hu ru m
      exact apart z ⟨k,by omega,hz⟩ v ⟨j,hj,hv⟩ ⟨_,rz,rv⟩
    rcases Nat.lt_or_eq_of_le hj with jlt | rfl
    · obtain ⟨k,hk,z,hz,rz⟩ := right.child jlt hv rv (inverse m)
      rw [undo_step] at rz
      exact apart u ⟨i,hi,hu⟩ z ⟨k,by omega,hz⟩ ⟨_,ru,rz⟩
    obtain ⟨n,rn⟩ := liftMove ru m
    exact miss u hu n v hv ⟨_,rn,rv⟩

/-- A reusable right-hand filter can serve multiple candidate roots.
The left union must miss it. For the additional move, a smaller filter
containing just the final right layer suffices. -/
theorem exclude_filter {K : Type} (key : State → K)
    (stable : ∀ g t, key (act g t) = key t)
    (left : Cover L a) (right : Cover R b)
    (root : Root L s) (goals : Goals R)
    (allRight lastRight : K → Prop)
    (stored : ∀ y, Seen R b y → allRight (key y))
    (storedLast : ∀ y, R b y → lastRight (key y))
    (zero : ∀ x, Seen L a x → ¬ allRight (key x))
    (one : ∀ x, L a x → ∀ m, ¬ lastRight (key (step x m))) :
    ¬ within s (a+b+1) := by
  apply exclude_one left right root goals
  · apply byKey key stable
    intro u hu v hv e
    exact zero u hu (e.symm ▸ stored v hv)
  · intro u hu m v hv h
    exact one u hu m ((h.sameKey key stable).symm ▸ storedLast v hv)

/-- An arbitrary legal witness with two checked radius-eleven covers
and the specified separation proves the global lower bound. -/
theorem exclude23 {K : Type} (key : State → K)
    (stable : ∀ g t, key (act g t) = key t)
    (left : Cover L 11) (right : Cover R 11)
    (root : Root L s) (goals : Goals R) (hs : legal s)
    (allRight lastRight : K → Prop)
    (stored : ∀ y, Seen R 11 y → allRight (key y))
    (storedLast : ∀ y, R 11 y → lastRight (key y))
    (zero : ∀ x, Seen L 11 x → ¬ allRight (key x))
    (one : ∀ x, L 11 x → ∀ m, ¬ lastRight (key (step x m))) :
    ¬ within s 23 ∧ ¬ upper 23 := by
  have no := exclude_filter key stable left right root goals allRight lastRight
    stored storedLast zero one
  exact ⟨no,fun up => no (up s hs)⟩

#print axioms exclude
#print axioms exclude23
#print axioms exclude_one
end Fto.Lower.TwoFronts
