import Fto.Lower.TwistCycle
import Fto.DiameterCertificate

/-! One solved ball for order_six.targets()[1136]. The relabeling after
the six-corner flip commutes with every move. We check all twelve frame
conditions and the eight probe maps for a symmetry-reduced ball. -/
namespace Fto.Lower.OrderSixBall
open Orbit
set_option maxHeartbeats 80000000
set_option maxRecDepth 16000

def target : State := readSite 0x2b2b2b2727272525252a2a2a2828282929292626262424241c202319221b1d1f1e211a18040006020301070500040103020605070402070106000305

def color (v : Nat) :=
  (0x3b3a393837363534333231302f2e2d2c2b27252a282926241c202319221b1d1f1e211a1817161514131211100f0e0d0c0b0a09080703010604050200 >>> (8*v)) % 256

def F (s : State) : State := color ∘ Twist.flip s

theorem start : F solved = target :=
  funext (by decide +kernel : ∀ i, F solved i = target i)

theorem step_F (s : State) (m : Move) : F (step s m) = step (F s) m := by
  unfold F
  rw [Twist.central]
  rfl

theorem run_F (s : State) (w : List Move) : F (run s w) = run (F s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change F (run (step s m) w) = _
    rw [ih,step_F]
    rfl

-- These paths use only positional rotations.
private def toZero : Fin 12 → List Generator
  | 1 => [0,0,1,0]
  | 2 => [0,1,0,0]
  | 3 => [1]
  | 4 => [0,0]
  | 5 => [0,0,1]
  | 6 => [0,1,0]
  | 7 => [1,0,0]
  | 8 => [0]
  | 9 => [1,0,1]
  | 10 => [0,1]
  | 11 => [1,0]
  | _ => []

theorem frame_start (r : Fin 12) : Related (F (frame r)) target := by
  have h : ∀ t i, transform (toZero t) (F (frame t)) i = target i := by decide +kernel
  rw [← funext (h r)]
  exact transform_related _ _

/-- The two solved balls may have different radii. -/
theorem split (a b : Nat) : within target (a+b) ↔
    ∃ x, within x a ∧ within (F x) b := by
  constructor
  · rintro ⟨w,l,g⟩
    refine ⟨run solved (w.take a),⟨undo (w.take a),?_,0,?_⟩,w.drop a,?_,?_⟩
    · rw [undo_length,List.length_take]; omega
    · rw [run_undo]
      exact funext (by decide +kernel : ∀ i, solved i = frame 0 i)
    · rw [List.length_drop]; omega
    · rw [run_F,start,← run_append,List.take_append_drop]
      exact g
  · rintro ⟨x,⟨w,l,r,e⟩,h⟩
    have fromFrame : within (F (frame r)) (a+b) := by
      apply prepend (u := undo w) (n := b)
      · rw [← run_F,← (run_eq x (frame r) w).mp e]
        exact h
      · rw [undo_length]; omega
    exact Orbit.expand (fun _ he => he.symm ▸ fromFrame) _ (frame_start r)

/-- Native generator paths for the eight probes, in order. -/
def path : Fin 8 → List Generator
  | 0 => []
  | 1 => [2]
  | 2 => [3]
  | 3 => [4]
  | 4 => [5]
  | 5 => [2, 4]
  | 6 => [3, 4]
  | 7 => [4, 2]

def probe (j : Fin 8) (x : State) : State := F (transform (path j) x)

-- For every input frame change, one new probe yields the same output
-- up to the supplied list of ordinary symmetry generators.
private def link : Fin 8 → Generator → Fin 8 × List Generator
  | 0, 0 => (0, [0])
  | 0, 1 => (0, [1])
  | 0, 2 => (4, [1, 5, 2])
  | 0, 3 => (2, [])
  | 0, 4 => (3, [])
  | 0, 5 => (4, [])
  | 1, 0 => (1, [0])
  | 1, 1 => (1, [0, 0, 1, 0])
  | 1, 2 => (0, [])
  | 1, 3 => (4, [2, 2, 1, 5])
  | 1, 4 => (7, [])
  | 1, 5 => (2, [2, 2, 1, 5])
  | 2, 0 => (2, [1, 0, 1])
  | 2, 1 => (2, [1])
  | 2, 2 => (2, [1, 2, 3])
  | 2, 3 => (0, [])
  | 2, 4 => (6, [])
  | 2, 5 => (1, [1, 5, 2])
  | 3, 0 => (3, [0, 0])
  | 3, 1 => (3, [1])
  | 3, 2 => (7, [])
  | 3, 3 => (6, [])
  | 3, 4 => (0, [])
  | 3, 5 => (7, [1, 5, 2])
  | 4, 0 => (4, [1, 0])
  | 4, 1 => (4, [1])
  | 4, 2 => (1, [2, 2, 1, 5])
  | 4, 3 => (1, [1, 5, 2])
  | 4, 4 => (5, [2, 2, 1, 5])
  | 4, 5 => (0, [])
  | 5, 0 => (5, [0, 0])
  | 5, 1 => (5, [0, 1, 0, 0])
  | 5, 2 => (3, [])
  | 5, 3 => (7, [3, 2, 2, 1])
  | 5, 4 => (4, [1, 5, 2])
  | 5, 5 => (6, [1, 5, 2])
  | 6, 0 => (6, [0, 1, 0])
  | 6, 1 => (6, [1])
  | 6, 2 => (6, [3, 2, 2, 1])
  | 6, 3 => (3, [])
  | 6, 4 => (2, [])
  | 6, 5 => (5, [2, 2, 1, 5])
  | 7, 0 => (7, [0, 0])
  | 7, 1 => (7, [0, 0, 1, 0])
  | 7, 2 => (5, [])
  | 7, 3 => (5, [1, 2, 3])
  | 7, 4 => (1, [])
  | 7, 5 => (3, [2, 2, 1, 5])

private def toggle (i : Site) : Site :=
  if i.val < 24 then Fin.ofNat 60 (i.val ^^^ 2) else i

private def pullSites : List Generator → Site → Site
  | [],i => i
  | g :: gs,i => pos g (pullSites gs i)

private def labels : List Generator → Nat → Nat
  | [],v => v
  | g :: gs,v => labels gs (col g v)

private theorem at_site (gs : List Generator) (x : State) (i : Site) :
    transform gs x i = labels gs (x (pullSites gs i)) := by
  induction gs generalizing x with
  | nil => rfl
  | cons g gs ih => exact ih (act g x)

private theorem at_probe (j : Fin 8) (x : State) (i : Site) :
    probe j x i = color (labels (path j) (x (pullSites (path j) (toggle i)))) :=
  congrArg color (at_site _ _ _)

private theorem transition (j : Fin 8) (k : Generator) {x : State} (h : Bounded x) :
    probe (link j k).1 (act k x) = transform (link j k).2 (probe j x) := by
  have sites : ∀ j k i,
      pos k (pullSites (path (link j k).1) (toggle i)) =
        pullSites (path j) (toggle (pullSites (link j k).2 i)) := by decide +kernel
  have cols : ∀ j k (v : Site),
      color (labels (path (link j k).1) (col k v.val)) =
        labels (link j k).2 (color (labels (path j) v.val)) := by decide +kernel
  funext i
  rw [at_site,at_probe,at_probe,act,sites]
  exact cols j k ⟨_,h _⟩

/-- An arbitrary representative can replace the actual midpoint.
Only the eight listed probes are needed on that representative. -/
theorem eight {x y : State} (hx : Bounded x) (h : Related x y) :
    ∃ j, Related (F x) (probe j y) := by
  suffices Bounded y ∧ ∃ j, Related (F x) (probe j y) from this.2
  unfold Related at h
  induction h with
  | start e => subst_vars; exact ⟨hx,0,.start rfl⟩
  | @change t k _ ih =>
    obtain ⟨ht,j,r⟩ := ih
    refine ⟨bounded_act k ht,(link j k).1,?_⟩
    rw [transition j k ht]
    exact connect r (transform_related _ _)

private theorem bounded {x : State} {a : Nat} (h : within x a) : Bounded x := by
  obtain ⟨w,_,r,e⟩ := h
  rw [(run_eq _ _ _).mp e]
  have aux : ∀ (v : List Move) (t : State), Bounded t → Bounded (run t v) := by
    intro v
    induction v with
    | nil => exact fun _ ht => ht
    | cons m v ih => exact fun t ht => ih (step t m) fun i => ht (src m i)
  exact aux _ _ ((by decide +kernel : ∀ r i, frame r i < 60) r)

/-- If representatives are actual ball elements, the query is exact. -/
theorem meet {a b : Nat} {R : State → Prop}
    (cover : ∀ x, within x a → ∃ y, R y ∧ Related x y)
    (sound : ∀ y, R y → within y a) :
    within target (a+b) ↔ ∃ y, R y ∧ ∃ j, within (probe j y) b := by
  rw [split]
  constructor
  · rintro ⟨x,hx,hit⟩
    obtain ⟨y,hy,h⟩ := cover x hx
    obtain ⟨j,r⟩ := eight (bounded hx) h
    exact ⟨y,hy,j,Orbit.expand (fun _ e => e.symm ▸ hit) _ r⟩
  · rintro ⟨y,hy,j,hit⟩
    have h := sound y hy
    exact ⟨transform (path j) y,Orbit.expand (fun _ e => e.symm ▸ h) _
      (transform_related _ _),hit⟩

/-- Return the output to the input coordinate system, as in the
colour-only lookup of six_ball.py. The fourth nonidentity path is [5]. -/
private def back (j : Fin 8) : List Generator :=
  if j = 1 then [2,2] else path j

def lift (j : Fin 8) (x : State) := transform (back j) (probe j x)

theorem lift_at (j : Fin 8) (x : State) (i : Site) :
    lift j x i = labels (back j) (color (labels (path j) (Twist.flip x i))) := by
  have sites : ∀ j i, pullSites (path j) (toggle (pullSites (back j) i)) = toggle i :=
    by decide +kernel
  rw [lift,at_site,at_probe,sites]
  rfl

/-- One generator between two copies of F gives an ordinary symmetry.
The identity only requires the native bound on labels. -/
private theorem sandwich {x : State} (h : Bounded x) :
    F (act 5 (F x)) = transform [0,5,0,2,3] x := by
  have sites : ∀ i, toggle (pos 5 (toggle i)) = pullSites [0,5,0,2,3] i := by decide +kernel
  have cols : ∀ v : Site, color (col 5 (color v.val)) = labels [0,5,0,2,3] v.val :=
    by decide +kernel
  funext i
  rw [at_site]
  change color (col 5 (color (x (toggle (pos 5 (toggle i)))))) = _
  rw [sites]
  exact cols ⟨_,h _⟩

/-- A crossing survives reversal even after choosing an arbitrary
representative of the destination orbit. The reverse probe may differ. -/
theorem reverse_lift {x y : State} (hx : Bounded x) {j : Fin 8}
    (r : Related (lift j x) y) : ∃ k, Related (lift k y) x := by
  let u := transform (path j) x
  have hu : Bounded u := transform_bounded _ hx
  have hf : Bounded (F u) := by
    intro i
    exact (by decide +kernel : ∀ v : Site, color v.val < 60) ⟨_,hu (toggle i)⟩
  have first : Related (F u) y := connect (transform_related (back j) _) r
  have turnBack : Related (act 5 (F u)) (F u) := symm hf (.change 5 (.start rfl))
  obtain ⟨k,hk⟩ := eight (bounded_act 5 hf) (connect turnBack first)
  rw [sandwich hu] at hk
  refine ⟨k,symm hx ?_⟩
  exact connect (transform_related (path j) _) (connect (transform_related [0,5,0,2,3] _)
    (connect hk (transform_related (back k) _)))

/-- For two copies of the same set the worker can compare bucket ranks
and skip strictly descending pairs, retaining ties. -/
theorem ordered_lifts (R : State → Prop) (rank : State → Nat)
    (bound : ∀ x, R x → Bounded x)
    (miss : ∀ x, R x → ∀ y, R y → rank x ≤ rank y → ∀ j, ¬ Related (lift j x) y) :
    ∀ x, R x → ∀ y, R y → ∀ j, ¬ Related (lift j x) y := by
  intro x hx y hy j hit
  rcases Nat.le_total (rank x) (rank y) with le | le
  · exact miss x hx y hy le j hit
  obtain ⟨k,hk⟩ := reverse_lift (bound x hx) hit
  exact miss y hy x hx le k hk

#print axioms lift_at
#print axioms ordered_lifts

/-- Constructive path from solved, independent of the orbit argument. -/
private def scramble : List Move := [
  1,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,9,3,0,
  1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,11,11,0,1,2,
  12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,3,15,0,1,2,12,0,
  1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,0,1,2,12,7,8,6,0,0,3,8,11,0,
  3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,8,14,0,4,8,6,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,
  11,14,0,12,5,0,3,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,11,8,13,9,11,8,5,3,0,3,8,11,0,
  3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,11,13,0,3,1,5,14,3,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,0,
  3,8,11,11,6,13,11,0,14,0,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,8,6,8,3,1,11,2,6,0,3,
  8,11,0,3,8,11,0,3,8,11,0,3,8,11,0,3,8,11,14,10,3,9,14,11,4,0,0,3,8,11,0,3,8,11,0,3,8,11,0,3,
  8,11,0,3,8,11,8,12,3,6,15,14,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,
  3,0,3,8,3,0,3,8,3,0,3,8,6,7,4,9,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,
  8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,0,1,12,14,11,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,
  3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,6,14,4,11,3,0,3,8,3,0,3,8,3,0,3,8,3,
  0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,12,6,5,7,13,14,3,0,3,8,3,0,
  3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,3,0,3,8,6,5,15,13,3,0,
  3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,11,
  12,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,
  11,4,11,4,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,
  0,3,0,11,12,3,4,8,6,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,
  11,0,3,0,11,0,3,0,11,14,0,12,8,6,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,0,11,0,3,
  0,11,0,3,0,11,0,3,0,11,0,3,0,11,14,0]

theorem reachable : legal target := by
  refine ⟨scramble,funext ?_⟩
  have check : ∀ i, solved (pull scramble i) = target i := by decide +kernel
  intro i
  exact (pull_run solved scramble i).trans (check i)

/-- This target has a positive witness. No negative certificate is possible at 23. -/
theorem solved23 : within target 23 :=
  DiameterCertificate.within_by_word target [14,7,13,3,5,14,10,0,9,14,10,0,10,13,8,6,8,15,14,15,11,7,11]
    10 23 (by decide +kernel) (by decide +kernel)

#print axioms solved23

/-- Supersets are enough for exclusion. B must accept every member of
the solved ball, not just one representative of each orbit. -/
theorem exclude {d : Nat} {R B : State → Prop}
    (cover : ∀ x, within x d → ∃ y, R y ∧ Related x y)
    (safe : ∀ x, within x d → B x)
    (zero : ∀ y, R y → ∀ j, ¬ B (probe j y))
    (one : ∀ y, R y → ∀ j m, ¬ B (step (probe j y) m)) :
    ¬ within target (d+d+1) := by
  rw [Nat.add_assoc,split]
  rintro ⟨x,hx,hit⟩
  obtain ⟨y,hy,h⟩ := cover x hx
  obtain ⟨j,r⟩ := eight (bounded hx) h
  have moved : within (probe j y) (d+1) := Orbit.expand (fun _ e => e.symm ▸ hit) _ r
  obtain ⟨w,l,g⟩ := moved
  cases w with
  | nil => exact zero y hy j (safe _ ⟨[],Nat.zero_le _,g⟩)
  | cons m w => exact one y hy j m (safe _ ⟨w,Nat.le_of_succ_le_succ l,g⟩)

theorem exclude23 {R B : State → Prop}
    (cover : ∀ x, within x 11 → ∃ y, R y ∧ Related x y)
    (safe : ∀ x, within x 11 → B x)
    (zero : ∀ y, R y → ∀ j, ¬ B (probe j y))
    (one : ∀ y, R y → ∀ j m, ¬ B (step (probe j y) m)) :
    ¬ within target 23 ∧ ¬ upper 23 := by
  have no := exclude cover safe zero one
  exact ⟨no,fun up => no (up target reachable)⟩

#print axioms frame_start
#print axioms split
#print axioms eight
#print axioms meet
#print axioms reachable
#print axioms exclude23
end Fto.Lower.OrderSixBall
