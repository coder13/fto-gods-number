import Fto.Symmetry
import Lean

/-! Costed unions of arrivals. The frame map is supplied by the caller, so
    membership is always tested in one common frame. -/
namespace Fto.Construct23.ArrivalUnion
open Fto

/-! Weighted accounting for a finite list of canonical representatives.
    The caller supplies orbit sizes as weights and checks uniqueness of the
    representative list. The identities also hold for lists with repeats,
    where they count entries rather than distinct states. -/
namespace Accounting
def mass (xs : List State) (weight : State → Nat) (p : State → Bool) : Nat :=
  (xs.map fun s => if p s then weight s else 0).sum

theorem union_fresh (xs : List State) (w : State → Nat) (p q : State → Bool) :
    mass xs w (fun s => p s || q s) =
      mass xs w p + mass xs w (fun s => q s && !p s) := by
  induction xs with
  | nil => rfl
  | cons s xs ih =>
    cases hp : p s <;> cases hq : q s <;>
      simp [mass, hp, hq] at * <;> omega

theorem inclusion_exclusion (xs : List State) (w : State → Nat) (p q : State → Bool) :
    mass xs w (fun s => p s || q s) + mass xs w (fun s => p s && q s) =
      mass xs w p + mass xs w q := by
  induction xs with
  | nil => rfl
  | cons s xs ih =>
    cases hp : p s <;> cases hq : q s <;>
      simp [mass, hp, hq] at * <;> omega

theorem complement (xs : List State) (w : State → Nat) (p : State → Bool) :
    mass xs w p + mass xs w (fun s => !p s) = mass xs w (fun _ => true) := by
  induction xs with
  | nil => rfl
  | cons s xs ih =>
    cases hp : p s <;> simp [mass, hp] at * <;> omega
end Accounting

def back : List Move → List Move
  | [] => []
  | m :: w => back w ++ [inverse m]

theorem back_length (w : List Move) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back, List.length_append, ih]

theorem undo (s : State) (w : List Move) : run (run s w) (back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (run (step s m) w) (back w ++ [inverse m]) = s
    rw [run_append, ih]
    exact undo_step s m

theorem back_append (u v : List Move) : back (u ++ v) = back v ++ back u := by
  induction u with
  | nil => simp [back]
  | cons m u ih => simp [back, ih, List.append_assoc]

theorem back_back (u : List Move) : back (back u) = u := by
  have inv_inv : ∀ m : Move, inverse (inverse m) = m := by decide +kernel
  induction u with
  | nil => rfl
  | cons m u ih => simp [back, back_append, ih, inv_inv]

theorem undo_right (s : State) (w : List Move) : run (run s (back w)) w = s := by
  simpa only [back_back] using undo s (back w)

/-- Moving a correction across an arrival requires conjugating it. The
    conjugate is charged at its actual length unless a rewrite is certified. -/
theorem conjugate_bridge (s : State) (arrival correction : List Move) :
    run (run s (arrival ++ correction ++ back arrival)) arrival =
      run (run s arrival) correction := by
  simp only [run_append, undo_right]

theorem conjugate_cost (arrival correction : List Move) :
    (arrival ++ correction ++ back arrival).length =
      2 * arrival.length + correction.length := by
  simp only [List.length_append, back_length]
  omega

theorem solved_goal : goal solved := by
  have h : ∀ i : Site, Fin.ofNat 60 (readSite (frameRow 0) i) = i :=
    by decide +kernel
  exact ⟨0, funext fun i => (congrArg solved (h i)).symm⟩

structure Arrivals (N : Nat) (κ : Type) where
  arrival : Fin N → List Move
  correction : Fin N → κ → List Move
  enabled : Fin N → κ → Prop

namespace Arrivals
variable {N : Nat} {κ : Type} (a : Arrivals N κ)

def emit (i : Fin N) (k : κ) := run (run solved (a.correction i k)) (a.arrival i)
def cost (i : Fin N) (k : κ) := (a.correction i k).length + (a.arrival i).length
def hit (n : Nat) (i : Fin N) (s : State) : Prop :=
  ∃ k, a.enabled i k ∧ a.cost i k ≤ n ∧ a.emit i k = s
def union (n : Nat) (s : State) : Prop := ∃ i, a.hit n i s
def missing (n : Nat) (s : State) : Prop := ∀ i, ¬ a.hit n i s

def overlap (n : Nat) (i j : Fin N) (s : State) : Prop :=
  a.hit n i s ∧ a.hit n j s

theorem overlap_iff (n : Nat) (i j : Fin N) (s : State) :
    a.overlap n i j s ↔
      ∃ k l, a.enabled i k ∧ a.enabled j l ∧ a.cost i k ≤ n ∧
        a.cost j l ≤ n ∧ a.emit i k = s ∧ a.emit j l = s := by
  constructor
  · rintro ⟨⟨k, hk, hc, he⟩, ⟨l, hl, hd, hf⟩⟩
    exact ⟨k, l, hk, hl, hc, hd, he, hf⟩
  · rintro ⟨k, l, hk, hl, hc, hd, he, hf⟩
    exact ⟨⟨k, hk, hc, he⟩, ⟨l, hl, hd, hf⟩⟩

/-- A certified rewrite may reduce the concatenation across the boundary.
    Charge the actual route only after checking its full-state endpoint. -/
theorem rewritten_covered (i : Fin N) (k : κ) (route : List Move)
    {n : Nat} (cost : route.length ≤ n) (endpoint : run solved route = a.emit i k) :
    within (a.emit i k) n := by
  refine ⟨back route, by simpa only [back_length] using cost, ?_⟩
  rw [← endpoint, undo]
  exact solved_goal

/-- The projection can be an edge or checkerboard key. All arrivals must
    have the same key after every enabled correction. -/
theorem hit_in_block {B : Type} (key : State → B) (b : B)
    (same : ∀ i k, a.enabled i k → key (a.emit i k) = b)
    {n : Nat} {i : Fin N} {s : State} (h : a.hit n i s) : key s = b := by
  obtain ⟨k, hk, _, rfl⟩ := h
  exact same i k hk

theorem hit_covered {n : Nat} {i : Fin N} {s : State} (h : a.hit n i s) :
    within s n := by
  obtain ⟨k, _, hc, rfl⟩ := h
  refine ⟨back (a.arrival i) ++ back (a.correction i k), ?_, ?_⟩
  · simpa only [List.length_append, back_length, cost, Nat.add_comm] using hc
  · change goal (run (run (run solved (a.correction i k)) (a.arrival i))
        (back (a.arrival i) ++ back (a.correction i k)))
    rw [run_append, undo, undo]
    exact solved_goal

theorem union_covered {n : Nat} {s : State} (h : a.union n s) : within s n := by
  obtain ⟨i, hi⟩ := h
  exact a.hit_covered hi

theorem missing_iff (n : Nat) (s : State) : a.missing n s ↔ ¬ a.union n s := by
  constructor
  · intro h ⟨i, hi⟩; exact h i hi
  · intro h i hi; exact h ⟨i, hi⟩

theorem block_complete_iff {B : Type} (key : State → B) (b : B) (n : Nat) :
    (∀ s, key s = b → a.union n s) ↔
      (∀ s, key s = b → ¬ a.missing n s) := by
  classical
  constructor
  · intro h s hs hm
    exact (a.missing_iff n s).mp hm (h s hs)
  · intro h s hs
    exact Classical.byContradiction (fun hn => h s hs ((a.missing_iff n s).mpr hn))

theorem legal_block_complete_iff {B : Type} (key : State → B) (b : B) (n : Nat) :
    (∀ s, legal s → key s = b → a.union n s) ↔
      (∀ s, legal s → key s = b → ¬ a.missing n s) := by
  classical
  constructor
  · intro h s hs hb hm
    exact (a.missing_iff n s).mp hm (h s hs hb)
  · intro h s hs hb
    exact Classical.byContradiction (fun hn => h s hs hb ((a.missing_iff n s).mpr hn))

/-- First arrival in the chosen order. This partitions the union even when
    several arrivals or several corrections emit the same state. -/
def owner (n : Nat) (i : Fin N) (s : State) : Prop :=
  a.hit n i s ∧ ∀ j : Fin N, j.val < i.val → ¬ a.hit n j s

theorem owner_unique {n : Nat} {i j : Fin N} {s : State}
    (hi : a.owner n i s) (hj : a.owner n j s) : i = j := by
  apply Fin.ext
  apply Classical.byContradiction
  intro h
  rcases Nat.lt_or_gt_of_ne h with hl | hl
  · exact hj.2 i hl hi.1
  · exact hi.2 j hl hj.1

theorem owner_exists {n : Nat} {s : State} (h : a.union n s) :
    ∃ i, a.owner n i s := by
  classical
  have aux : ∀ v : Nat, ∀ i : Fin N, i.val = v → a.hit n i s →
      ∃ j, a.owner n j s := by
    intro v
    induction v using Nat.strongRecOn with
    | ind v ih =>
      intro i hv hi
      by_cases earlier : ∃ j : Fin N, j.val < i.val ∧ a.hit n j s
      · obtain ⟨j, hj, hh⟩ := earlier
        exact ih j.val (hv ▸ hj) j rfl hh
      · refine ⟨i, hi, ?_⟩
        intro j hj hh
        exact earlier ⟨j, hj, hh⟩
  obtain ⟨i, hi⟩ := h
  exact aux i.val i rfl hi

theorem union_owner (n : Nat) (s : State) :
    a.union n s ↔ ∃ i, a.owner n i s := by
  constructor
  · exact a.owner_exists
  · intro ⟨i, hi⟩; exact ⟨i, hi.1⟩

/-- Incremental credit relative to any previously certified region. -/
def fresh (old : State → Prop) (n : Nat) (s : State) :=
  a.union n s ∧ ¬ old s

theorem fresh_disjoint {old : State → Prop} {n : Nat} {s : State}
    (h : a.fresh old n s) : ¬ old s := h.2

theorem fresh_union (old : State → Prop) (n : Nat) (s : State) :
    (old s ∨ a.union n s) ↔ (old s ∨ a.fresh old n s) := by
  classical
  constructor
  · intro h
    by_cases ho : old s
    · exact Or.inl ho
    · exact Or.inr ⟨h.resolve_left ho, ho⟩
  · intro h
    exact h.imp id (fun hf => hf.1)
end Arrivals

/-! Frame transports and stabilizers. The laws describe an action on full
    states. In particular, equality of projected edges is insufficient. -/
structure Frames (G : Type) where
  act : G → State → State
  mul : G → G → G
  inv : G → G
  compose : ∀ g h s, act (mul g h) s = act g (act h s)
  inv_left : ∀ g s, act (inv g) (act g s) = s
  inv_right : ∀ g s, act g (act (inv g) s) = s

namespace Frames
variable {G : Type} (f : Frames G)
def stab (s : State) (g : G) : Prop := f.act g s = s

theorem same_image_iff (s : State) (g h : G) :
    f.act g s = f.act h s ↔ f.stab s (f.mul (f.inv h) g) := by
  constructor
  · intro e
    change f.act (f.mul (f.inv h) g) s = s
    rw [f.compose, e, f.inv_left]
  · intro e
    change f.act (f.mul (f.inv h) g) s = s at e
    rw [f.compose] at e
    have t := congrArg (f.act h) e
    rwa [f.inv_right] at t

/-- A normal form is a full-state image, with an explicit transporter. -/
structure Normalizer where
  normal : State → State
  transporter : State → G
  image : ∀ s, normal s = f.act (transporter s) s
  invariant : ∀ g s, normal (f.act g s) = normal s
  preserves : ∀ g s n, within (f.act g s) n → within s n

theorem normal_eq_iff (z : f.Normalizer) (s t : State) :
    z.normal s = z.normal t ↔ ∃ g, f.act g s = t := by
  constructor
  · intro e
    refine ⟨f.mul (f.inv (z.transporter t)) (z.transporter s), ?_⟩
    rw [f.compose, ← z.image s, e, z.image t, f.inv_left]
  · intro ⟨g, hg⟩
    rw [← hg, z.invariant]

theorem canonical_owner_invariant {N : Nat} {κ : Type} (z : f.Normalizer)
    (a : Arrivals N κ) (g : G) (s : State) (n : Nat) (i : Fin N) :
    a.owner n i (z.normal (f.act g s)) ↔ a.owner n i (z.normal s) := by
  rw [z.invariant]

theorem canonical_overlap_invariant {N : Nat} {κ : Type} (z : f.Normalizer)
    (a : Arrivals N κ) (g : G) (s : State) (n : Nat) (i j : Fin N) :
    a.overlap n i j (z.normal (f.act g s)) ↔ a.overlap n i j (z.normal s) := by
  rw [z.invariant]

theorem canonical_covered {N : Nat} {κ : Type} (z : f.Normalizer)
    (a : Arrivals N κ) {s : State} {n : Nat} (h : a.union n (z.normal s)) :
    within s n := by
  have hc := a.union_covered h
  rw [z.image s] at hc
  exact z.preserves _ _ _ hc

theorem canonical_complement {N : Nat} {κ : Type} (z : f.Normalizer)
    (a : Arrivals N κ) (n : Nat) (s : State) :
    a.missing n (z.normal s) ↔ ¬ a.union n (z.normal s) :=
  a.missing_iff n (z.normal s)
end Frames

/-! Right B actions use arrival first, then the B correction. They cannot
    in general be interchanged with the preceding arrival. -/
namespace Forward
variable {N : Nat} {κ : Type} (a : Arrivals N κ)

def emit (i : Fin N) (k : κ) := run (run solved (a.arrival i)) (a.correction i k)
def hit (n : Nat) (i : Fin N) (s : State) : Prop :=
  ∃ k, a.enabled i k ∧ a.cost i k ≤ n ∧ emit a i k = s
def union (n : Nat) (s : State) : Prop := ∃ i, hit a n i s
def missing (n : Nat) (s : State) : Prop := ∀ i, ¬ hit a n i s
def overlap (n : Nat) (i j : Fin N) (s : State) := hit a n i s ∧ hit a n j s

theorem hit_covered {n : Nat} {i : Fin N} {s : State} (h : hit a n i s) :
    within s n := by
  obtain ⟨k, _, hc, rfl⟩ := h
  refine ⟨back (a.correction i k) ++ back (a.arrival i), ?_, ?_⟩
  · simpa only [List.length_append, back_length, Arrivals.cost] using hc
  · change goal (run (run (run solved (a.arrival i)) (a.correction i k))
        (back (a.correction i k) ++ back (a.arrival i)))
    rw [run_append, undo, undo]
    exact solved_goal

theorem union_covered {n : Nat} {s : State} (h : union a n s) : within s n := by
  obtain ⟨i, hi⟩ := h
  exact hit_covered a hi

theorem missing_iff (n : Nat) (s : State) : missing a n s ↔ ¬ union a n s := by
  constructor
  · intro h ⟨i, hi⟩; exact h i hi
  · intro h i hi; exact h ⟨i, hi⟩

theorem overlap_iff (n : Nat) (i j : Fin N) (s : State) : overlap a n i j s ↔
    ∃ k l, a.enabled i k ∧ a.enabled j l ∧ a.cost i k ≤ n ∧ a.cost j l ≤ n ∧
      emit a i k = s ∧ emit a j l = s := by
  constructor
  · rintro ⟨⟨k, hk, hc, he⟩, ⟨l, hl, hd, hf⟩⟩
    exact ⟨k, l, hk, hl, hc, hd, he, hf⟩
  · rintro ⟨k, l, hk, hl, hc, hd, he, hf⟩
    exact ⟨⟨k, hk, hc, he⟩, ⟨l, hl, hd, hf⟩⟩

def owner (n : Nat) (i : Fin N) (s : State) :=
  hit a n i s ∧ ∀ j : Fin N, j.val < i.val → ¬ hit a n j s

theorem owner_unique {n : Nat} {i j : Fin N} {s : State}
    (hi : owner a n i s) (hj : owner a n j s) : i = j := by
  apply Fin.ext
  apply Classical.byContradiction
  intro h
  rcases Nat.lt_or_gt_of_ne h with hl | hl
  · exact hj.2 i hl hi.1
  · exact hi.2 j hl hj.1

theorem owner_exists {n : Nat} {s : State} (h : union a n s) : ∃ i, owner a n i s := by
  classical
  have aux : ∀ v : Nat, ∀ i : Fin N, i.val = v → hit a n i s → ∃ j, owner a n j s := by
    intro v
    induction v using Nat.strongRecOn with
    | ind v ih =>
      intro i hv hi
      by_cases earlier : ∃ j : Fin N, j.val < i.val ∧ hit a n j s
      · obtain ⟨j, hj, hh⟩ := earlier
        exact ih j.val (hv ▸ hj) j rfl hh
      · refine ⟨i, hi, ?_⟩
        intro j hj hh
        exact earlier ⟨j, hj, hh⟩
  obtain ⟨i, hi⟩ := h
  exact aux i.val i rfl hi

theorem native_covered {s normal : State} {n : Nat} (hn : legal normal)
    (transport : ∃ g : Symmetry.Index, s = Symmetry.act g normal)
    (h : union a n normal) : within s n := by
  obtain ⟨g, rfl⟩ := transport
  exact Symmetry.expand (Symmetry.legal_labels hn) (union_covered a h) g

theorem bridge (i : Fin N) (k : κ) :
    run (run solved (a.arrival i ++ a.correction i k ++ back (a.arrival i)))
      (a.arrival i) = emit a i k := conjugate_bridge solved _ _

/-- All words on the selected faces are valid finishes. This is the
    unbounded-word interface used for a B distance ball. -/
def wordArrivals (u : Fin N → List Move) (allowed : Move → Prop) : Arrivals N (List Move) where
  arrival := u
  correction _ w := w
  enabled _ w := ∀ m ∈ w, allowed m

/-! A route between arrivals certifies containment of their costed balls.
    Equality here is on the aligned full state. An edge-only match does not
    establish the premise. -/
theorem dominated {u : Fin N → List Move} {allowed : Move → Prop}
    {i j : Fin N} (r : List Move) (hr : ∀ m ∈ r, allowed m)
    (endpoint : run (run solved (u i)) r = run solved (u j))
    (cost : (u i).length + r.length ≤ (u j).length) {n : Nat} {s : State}
    (h : hit (wordArrivals u allowed) n j s) : hit (wordArrivals u allowed) n i s := by
  obtain ⟨k, hk, hc, he⟩ := h
  refine ⟨r ++ k, ?_, ?_, ?_⟩
  · intro m hm
    rcases List.mem_append.mp hm with hmr | hmk
    · exact hr m hmr
    · exact hk m hmk
  · change k.length + (u j).length ≤ n at hc
    change (r ++ k).length + (u i).length ≤ n
    rw [List.length_append]
    omega
  · change run (run solved (u i)) (r ++ k) = s
    rw [run_append, endpoint]
    exact he
end Forward

/-! Pruning a whole list of arrivals using witnessed B routes. -/
namespace Pruning
variable {N : Nat} (u : Fin N → List Move) (allowed : Move → Prop)

def precedes (i j : Fin N) : Prop := ∃ r : List Move,
  (∀ m ∈ r, allowed m) ∧ run (run solved (u i)) r = run solved (u j) ∧
    (u i).length + r.length ≤ (u j).length

theorem reflexive (i : Fin N) : precedes u allowed i i := by
  exact ⟨[], by simp, rfl, by simp⟩

theorem transitive {i j l : Fin N} (h : precedes u allowed i j)
    (g : precedes u allowed j l) : precedes u allowed i l := by
  obtain ⟨r, hr, er, cr⟩ := h
  obtain ⟨t, ht, et, ct⟩ := g
  refine ⟨r ++ t, ?_, ?_, ?_⟩
  · intro m hm
    rcases List.mem_append.mp hm with h | h
    · exact hr m h
    · exact ht m h
  · rw [run_append, er, et]
  · rw [List.length_append]
    omega

def rank (i : Fin N) := (u i).length * (N + 1) + i.val
def kept (i : Fin N) : Prop := ∀ j, precedes u allowed j i → rank u i ≤ rank u j

theorem has_kept (i : Fin N) : ∃ j, kept u allowed j ∧ precedes u allowed j i := by
  classical
  have aux : ∀ v : Nat, ∀ i : Fin N, rank u i = v →
      ∃ j, kept u allowed j ∧ precedes u allowed j i := by
    intro v
    induction v using Nat.strongRecOn with
    | ind v ih =>
      intro i hi
      by_cases h : ∃ j, precedes u allowed j i ∧ rank u j < rank u i
      · obtain ⟨j, hj, hjr⟩ := h
        obtain ⟨l, hl, hlj⟩ := ih (rank u j) (hi ▸ hjr) j rfl
        exact ⟨l, hl, transitive u allowed hlj hj⟩
      · refine ⟨i, ?_, reflexive u allowed i⟩
        intro j hj
        exact Nat.le_of_not_gt (fun hlt => h ⟨j, hj, hlt⟩)
  exact aux _ i rfl

theorem hit_kept {n : Nat} {i : Fin N} {s : State}
    (h : Forward.hit (Forward.wordArrivals u allowed) n i s) :
    ∃ j, kept u allowed j ∧ Forward.hit (Forward.wordArrivals u allowed) n j s := by
  obtain ⟨j, hj, r, hr, er, cr⟩ := has_kept u allowed i
  exact ⟨j, hj, Forward.dominated r hr er cr h⟩

theorem union_kept_iff (n : Nat) (s : State) :
    Forward.union (Forward.wordArrivals u allowed) n s ↔
      ∃ j, kept u allowed j ∧ Forward.hit (Forward.wordArrivals u allowed) n j s := by
  constructor
  · intro h
    obtain ⟨i, hi⟩ := h
    exact hit_kept u allowed hi
  · intro ⟨j, _, hj⟩
    exact ⟨j, hj⟩
end Pruning

/-- Bridge to the repository's certified 576-index symmetry table. The
    transporter must be supplied in the direction from normal to original. -/
theorem native_canonical_covered {N : Nat} {κ : Type} (a : Arrivals N κ)
    {s normal : State} {n : Nat} (hn : legal normal)
    (transport : ∃ g : Symmetry.Index, s = Symmetry.act g normal)
    (hit : a.union n normal) : within s n := by
  obtain ⟨g, rfl⟩ := transport
  exact Symmetry.expand (Symmetry.legal_labels hn) (a.union_covered hit) g

theorem upper_of_forward_native_frames {N : Nat} {κ : Type} (a : Arrivals N κ) (n : Nat)
    (representatives : ∀ s, legal s → ∃ normal, legal normal ∧
      (∃ g : Symmetry.Index, s = Symmetry.act g normal) ∧ Forward.union a n normal) : upper n := by
  intro s hs
  obtain ⟨normal, hn, ht, hu⟩ := representatives s hs
  exact Forward.native_covered a hn ht hu

def nativeStabilizer (s : State) (g : Symmetry.Index) : Prop := Symmetry.act g s = s

theorem native_stabilizer_bridge (s : State) (u k : List Move) (g : Symmetry.Index) :
    nativeStabilizer (run (run s (u ++ k ++ back u)) u) g ↔
      nativeStabilizer (run (run s u) k) g := by
  rw [conjugate_bridge]

theorem native_frame_bridge (s : State) (u k : List Move) (g : Symmetry.Index) :
    Symmetry.act g (run (run s (u ++ k ++ back u)) u) =
      Symmetry.act g (run (run s u) k) := by rw [conjugate_bridge]

theorem native_stabilizer_iff (s : State) (g : Symmetry.Index) :
    nativeStabilizer s g ↔ Symmetry.act g s = s := Iff.rfl

theorem native_orbit_iff {s t : State} (hs : legal s) :
    Orbit.From (· = s) t ↔ ∃ g : Symmetry.Index, Symmetry.act g s = t :=
  Symmetry.orbit_iff (Symmetry.legal_labels hs)

/-- The remaining global obligation is coverage of all legal normal forms.
    An empty complement for a sampled set alone cannot supply this hypothesis. -/
theorem upper_of_native_frames {N : Nat} {κ : Type} (a : Arrivals N κ) (n : Nat)
    (representatives : ∀ s, legal s → ∃ normal, legal normal ∧
      (∃ g : Symmetry.Index, s = Symmetry.act g normal) ∧ a.union n normal) : upper n := by
  intro s hs
  obtain ⟨normal, hn, ht, hu⟩ := representatives s hs
  exact native_canonical_covered a hn ht hu

/-! Small concrete check of the interface. This example fixes labelled edges.
    It makes no claim about a complete checkerboard fibre. -/
namespace Example
/-! Faces 3, 4, 6, 7 and their inverses form the B move set in
    global_checker_route.py. Both finishes below are nonempty B words. -/
def bControl : Arrivals 2 Unit where
  arrival i := if i.val = 0 then [0] else [0, 3]
  correction i _ := if i.val = 0 then [3, 3] else [3]
  enabled _ _ := True

theorem b_letters : ∀ (i : Fin 2) (m : Move), m ∈ bControl.correction i () →
    m.val % 8 ∈ ([3, 4, 6, 7] : List Nat) := by decide +kernel

theorem b_overlap : Forward.overlap bControl 23 0 1 (run solved [0, 3, 3]) := by
  exact ⟨⟨(), True.intro, by decide, rfl⟩, ⟨(), True.intro, by decide, rfl⟩⟩

theorem b_order_matters : run solved [0, 3, 3] ≠ run solved [3, 3, 0] := by
  intro e
  have h := congrArg (fun s : State => s 0) e
  have ne : run solved [0, 3, 3] 0 ≠ run solved [3, 3, 0] 0 := by decide +kernel
  exact ne h

def bWords : Arrivals 2 (List Move) :=
  Forward.wordArrivals (fun i => if i.val = 0 then [0] else [0, 3])
    (fun m => m.val % 8 ∈ ([3, 4, 6, 7] : List Nat))

theorem b_dominated {n : Nat} {s : State} (h : Forward.hit bWords n 1 s) :
    Forward.hit bWords n 0 s := by
  apply Forward.dominated [3] (i := 0) (j := 1) (h := h)
  · intro m hm
    have e : m = 3 := by simpa using hm
    subst m
    decide
  · rfl
  · decide

def arrivals : Arrivals 2 (Fin 2) where
  arrival i := if i.val = 0 then [] else [0, 1, 8, 9]
  correction _ k := if k.val = 0 then [] else [0, 3, 0, 2, 8, 11, 0, 10, 0]
  enabled _ _ := True

def edgeKey (s : State) (i : Fin 12) : Nat := s (Fin.ofNat 60 (24 + i.val))

theorem fixed_edge : ∀ i k, edgeKey (arrivals.emit i k) = edgeKey solved := by
  have h : ∀ (i k : Fin 2) (q : Fin 12),
      edgeKey (arrivals.emit i k) q = edgeKey solved q := by decide +kernel
  intro i k
  funext q
  exact h i k q

theorem cost_bound : ∀ i k, arrivals.cost i k ≤ 23 := by decide +kernel

theorem covered (i k : Fin 2) : within (arrivals.emit i k) 23 := by
  apply arrivals.hit_covered
  exact ⟨k, True.intro, cost_bound i k, rfl⟩

theorem distinct : ∀ i j k l,
    arrivals.emit i k = arrivals.emit j l → i = j ∧ k = l := by
  have h : ∀ (i j k l : Fin 2),
      (∀ q : Site, arrivals.emit i k q = arrivals.emit j l q) → i = j ∧ k = l :=
    by decide +kernel
  intro i j k l e
  exact h i j k l (fun q => congrArg (fun s : State => s q) e)

theorem disjoint (s : State) : ¬ arrivals.overlap 23 0 1 s := by
  intro h
  obtain ⟨⟨k, _, _, hk⟩, ⟨l, _, _, hl⟩⟩ := h
  have e := (distinct 0 1 k l (hk.trans hl.symm)).1
  exact (by decide : (0 : Fin 2) ≠ 1) e

def duplicate : Arrivals 2 Unit where
  arrival i := if i.val = 0 then [] else [0, 8]
  correction _ _ := []
  enabled _ _ := True

theorem duplicate_overlap : duplicate.overlap 23 0 1 solved := by
  have e : duplicate.emit 1 () = solved := undo_step solved 0
  exact ⟨⟨(), True.intro, by decide, rfl⟩, ⟨(), True.intro, by decide, e⟩⟩

theorem duplicate_first_owner : duplicate.owner 23 0 solved := by
  refine ⟨duplicate_overlap.1, ?_⟩
  intro j hj
  have : j.val < 0 := hj
  omega
end Example

/-! Several independently transported regions in one destination. A source
    predicate may encode any tail, cost mask or arrival family. All membership
    and ownership tests below are on the complete destination state. -/
namespace Images
noncomputable section

structure Offers (N n : Nat) where
  source : Fin N → State → Prop
  frame : Fin N → Symmetry.Index
  legal_source : ∀ i t, source i t → legal t
  covered_source : ∀ i t, source i t → within t n

namespace Offers
variable {N n : Nat} (a : Offers N n)

def hit (i : Fin N) (s : State) : Prop :=
  ∃ t, a.source i t ∧ Symmetry.act (a.frame i) t = s
def union (s : State) : Prop := ∃ i, a.hit i s
def hole (s : State) : Prop := ∀ i, ∀ t, a.source i t → Symmetry.act (a.frame i) t ≠ s

theorem hole_iff (s : State) : a.hole s ↔ ¬ a.union s := by
  constructor
  · intro h ⟨i, t, ht, he⟩
    exact h i t ht he
  · intro h i t ht he
    exact h ⟨i, t, ht, he⟩

theorem covered {s : State} (h : a.union s) : within s n := by
  obtain ⟨i, t, ht, rfl⟩ := h
  exact Symmetry.expand (Symmetry.legal_labels (a.legal_source i t ht))
    (a.covered_source i t ht) (a.frame i)

theorem same_block {E : Type} (key : State → E) (e : E)
    (aligned : ∀ i t, a.source i t → key (Symmetry.act (a.frame i) t) = e)
    {s : State} (h : a.union s) : key s = e := by
  obtain ⟨i, t, ht, rfl⟩ := h
  exact aligned i t ht

theorem complete_iff {E : Type} (key : State → E) (e : E) :
    (∀ s, legal s → key s = e → a.union s) ↔
      (∀ s, legal s → key s = e → ¬ a.hole s) := by
  classical
  constructor
  · intro h s hs he hh
    exact (a.hole_iff s).mp hh (h s hs he)
  · intro h s hs he
    exact Classical.byContradiction fun hn => h s hs he ((a.hole_iff s).mpr hn)

def owner (i : Fin N) (s : State) : Prop :=
  a.hit i s ∧ ∀ j : Fin N, j.val < i.val → ¬ a.hit j s

theorem owner_unique {i j : Fin N} {s : State}
    (hi : a.owner i s) (hj : a.owner j s) : i = j := by
  apply Fin.ext
  apply Classical.byContradiction
  intro h
  rcases Nat.lt_or_gt_of_ne h with hl | hl
  · exact hj.2 i hl hi.1
  · exact hi.2 j hl hj.1

theorem owner_exists {s : State} (h : a.union s) : ∃ i, a.owner i s := by
  classical
  have aux : ∀ v : Nat, ∀ i : Fin N, i.val = v → a.hit i s → ∃ j, a.owner j s := by
    intro v
    induction v using Nat.strongRecOn with
    | ind v ih =>
      intro i hv hi
      by_cases earlier : ∃ j : Fin N, j.val < i.val ∧ a.hit j s
      · obtain ⟨j, hj, hh⟩ := earlier
        exact ih j.val (hv ▸ hj) j rfl hh
      · refine ⟨i, hi, ?_⟩
        intro j hj hh
        exact earlier ⟨j, hj, hh⟩
  obtain ⟨i, hi⟩ := h
  exact aux i.val i rfl hi

theorem owner_iff (s : State) : a.union s ↔ ∃ i, a.owner i s :=
  ⟨a.owner_exists, fun ⟨i, hi⟩ => ⟨i, hi.1⟩⟩

def count (is : List (Fin N)) (s : State) : Nat := by
  classical
  exact (is.filter fun i => decide (a.hit i s)).length

theorem count_zero (is : List (Fin N)) (s : State) :
    a.count is s = 0 ↔ ∀ i ∈ is, ¬ a.hit i s := by
  classical
  induction is with
  | nil => simp [count]
  | cons i is ih =>
    by_cases h : a.hit i s <;> simp [count, h] at * <;> assumption

theorem count_le_one (is : List (Fin N)) (s : State) (unique :
    ∀ i j, a.hit i s → a.hit j s → i = j) (nd : is.Nodup) : a.count is s ≤ 1 := by
  classical
  induction is with
  | nil => simp [count]
  | cons i is ih =>
    obtain ⟨hn, hd⟩ := List.nodup_cons.mp nd
    by_cases h : a.hit i s
    · have hz : a.count is s = 0 := (a.count_zero is s).mpr (by
        intro j hj hh
        exact hn ((unique i j h hh) ▸ hj))
      simp [count, h] at *
      omega
    · simpa [count, h] using ih hd

/-- Count all offers including overlaps. A per-state multiplicity bound
    gives a bound on this sum for any finite list of destination states. -/
def total (states : List State) (is : List (Fin N)) : Nat :=
  (states.map (a.count is)).sum

theorem total_le (states : List State) (is : List (Fin N)) (b : Nat)
    (bound : ∀ s ∈ states, a.count is s ≤ b) : a.total states is ≤ states.length * b := by
  induction states with
  | nil => simp [total]
  | cons s ss ih =>
    have h := bound s (by simp)
    have ht := ih (fun t h => bound t (by simp [h]))
    simp only [total, List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul] at *
    omega

theorem fresh_covered (old : State → Prop) {s : State}
    (h : a.union s ∧ ¬ old s) : within s n := a.covered h.1
end Offers

-- Families can use different tails and transports internally. Their holes
-- intersect in the destination frame, even when neither family is complete.
theorem complementary {N M n : Nat} (a : Offers N n) (b : Offers M n)
    {s : State} (no_common_hole : ¬ (a.hole s ∧ b.hole s)) : within s n := by
  classical
  by_cases ha : a.union s
  · exact a.covered ha
  · by_cases hb : b.union s
    · exact b.covered hb
    · exact False.elim (no_common_hole ⟨(a.hole_iff s).mpr ha, (b.hole_iff s).mpr hb⟩)

theorem complementary_block {N M n : Nat} (a : Offers N n) (b : Offers M n)
    {E : Type} (key : State → E) (e : E)
    (disjoint_holes : ∀ s, legal s → key s = e → ¬ (a.hole s ∧ b.hole s)) :
    ∀ s, legal s → key s = e → within s n := by
  intro s hs he
  exact complementary a b (disjoint_holes s hs he)

theorem overlap_iff {N n : Nat} (a : Offers N n) (i j : Fin N) (s : State) :
    (a.hit i s ∧ a.hit j s) ↔ ∃ t u, a.source i t ∧ a.source j u ∧
      Symmetry.act (a.frame i) t = s ∧ Symmetry.act (a.frame j) u = s := by
  constructor
  · rintro ⟨⟨t, ht, he⟩, ⟨u, hu, hf⟩⟩
    exact ⟨t, u, ht, hu, he, hf⟩
  · rintro ⟨t, u, ht, hu, he, hf⟩
    exact ⟨⟨t, ht, he⟩, ⟨u, hu, hf⟩⟩

end
end Images

/-- Extend a solved region by a tail, charging its actual length. -/
theorem extend_tail {s : State} {n m : Nat} (tail : List Move)
    (h : within s n) (cost : n + tail.length ≤ m) : within (run s tail) m := by
  obtain ⟨w, hw, hg⟩ := h
  refine ⟨back tail ++ w, ?_, ?_⟩
  · rw [List.length_append, back_length]
    omega
  · rw [run_append, undo]
    exact hg

/-! Different tails may send different transported regions into the same
    destination. Pullback through each tail gives exact membership tests. -/
namespace TailImages

theorem run_injective (w : List Move) : Function.Injective (fun s : State => run s w) := by
  intro s t h
  have e := congrArg (fun x => run x (back w)) h
  simpa only [undo] using e

theorem push_pull (s t : State) (w : List Move) :
    run s w = t ↔ s = run t (back w) := by
  constructor
  · intro h
    have e := congrArg (fun x => run x (back w)) h
    simpa only [undo] using e
  · intro h
    rw [h, undo_right]

structure Offers (N n : Nat) where
  base : Fin N → State → Prop
  frame : Fin N → Symmetry.Index
  tail : Fin N → List Move
  base_budget : Fin N → Nat
  legal_base : ∀ i t, base i t → legal t
  covered_base : ∀ i t, base i t → within t (base_budget i)
  budget : ∀ i, base_budget i + (tail i).length ≤ n

namespace Offers
variable {N n : Nat} (a : Offers N n)

def hit (i : Fin N) (s : State) : Prop := ∃ t, a.base i t ∧
  run (Symmetry.act (a.frame i) t) (a.tail i) = s
def union (s : State) : Prop := ∃ i, a.hit i s
def hole (s : State) : Prop := ∀ i, ¬ ∃ t, a.base i t ∧
  Symmetry.act (a.frame i) t = run s (back (a.tail i))

theorem hit_pullback (i : Fin N) (s : State) : a.hit i s ↔ ∃ t, a.base i t ∧
    Symmetry.act (a.frame i) t = run s (back (a.tail i)) := by
  constructor
  · rintro ⟨t, ht, he⟩
    exact ⟨t, ht, (push_pull _ _ _).mp he⟩
  · rintro ⟨t, ht, he⟩
    exact ⟨t, ht, (push_pull _ _ _).mpr he⟩

theorem hole_iff (s : State) : a.hole s ↔ ¬ a.union s := by
  constructor
  · intro h ⟨i, hi⟩
    exact h i ((a.hit_pullback i s).mp hi)
  · intro h i hi
    exact h ⟨i, (a.hit_pullback i s).mpr hi⟩

theorem covered {s : State} (h : a.union s) : within s n := by
  obtain ⟨i, t, ht, rfl⟩ := h
  exact extend_tail (a.tail i)
    (Symmetry.expand (Symmetry.legal_labels (a.legal_base i t ht))
      (a.covered_base i t ht) (a.frame i)) (a.budget i)

theorem overlap_pullback (i j : Fin N) (s : State) : (a.hit i s ∧ a.hit j s) ↔
    (∃ t, a.base i t ∧ Symmetry.act (a.frame i) t = run s (back (a.tail i))) ∧
    (∃ t, a.base j t ∧ Symmetry.act (a.frame j) t = run s (back (a.tail j))) :=
  and_congr (a.hit_pullback i s) (a.hit_pullback j s)

theorem complete_block {E : Type} (key : State → E) (e : E)
    (no_holes : ∀ s, legal s → key s = e → ¬ a.hole s) :
    ∀ s, legal s → key s = e → within s n := by
  classical
  intro s hs he
  apply a.covered
  exact Classical.byContradiction fun hn => no_holes s hs he ((a.hole_iff s).mpr hn)
end Offers

namespace Control
def seed (i : Fin 2) : List Move := if i.val = 0 then [0] else [0,3]
def finish (i : Fin 2) : List Move := if i.val = 0 then [3,3] else [3]

theorem seed_legal (i : Fin 2) : legal (run solved (seed i)) := ⟨_, rfl⟩
theorem seed_covered (i : Fin 2) : within (run solved (seed i)) 2 := by
  refine ⟨back (seed i), ?_, ?_⟩
  · rw [back_length]
    have h : ∀ i : Fin 2, (seed i).length ≤ 2 := by decide +kernel
    exact h i
  · rw [undo]
    exact solved_goal

theorem identity_frame (i : Fin 2) :
    Symmetry.act (0,0) (run solved (seed i)) = run solved (seed i) := by
  have h : ∀ (i : Fin 2) (j : Site),
      Symmetry.act (0,0) (run solved (seed i)) j = run solved (seed i) j := by
    decide +kernel
  exact funext (h i)

def offers : Offers 2 4 where
  base i t := t = run solved (seed i)
  frame _ := (0,0)
  tail := finish
  base_budget _ := 2
  legal_base i t h := h ▸ seed_legal i
  covered_base i t h := h ▸ seed_covered i
  budget i := by
    have h : ∀ i : Fin 2, 2 + (finish i).length ≤ 4 := by decide +kernel
    exact h i

theorem overlap : offers.hit 0 (run solved [0,3,3]) ∧ offers.hit 1 (run solved [0,3,3]) := by
  constructor
  · refine ⟨run solved (seed 0), rfl, ?_⟩
    change run (Symmetry.act (0,0) (run solved (seed 0))) (finish 0) = _
    rw [identity_frame]
    rfl
  · refine ⟨run solved (seed 1), rfl, ?_⟩
    change run (Symmetry.act (0,0) (run solved (seed 1))) (finish 1) = _
    rw [identity_frame]
    rfl
end Control
end TailImages

/-! Finite disjoint image lists give exact counts. The cross-image hypothesis
    is deliberately separate from injectivity within each source list. -/
namespace FiniteImages
variable {α β : Type}

theorem map_nodup (f : α → β) (xs : List α) (nd : xs.Nodup)
    (inj : ∀ x ∈ xs, ∀ y ∈ xs, f x = f y → x = y) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hn, hd⟩ := List.nodup_cons.mp nd
    apply List.nodup_cons.mpr
    constructor
    · intro h
      obtain ⟨y, hy, he⟩ := List.mem_map.mp h
      apply hn
      have e := inj y (by simp [hy]) x (by simp) he
      simpa only [e] using hy
    · apply ih hd
      intro y hy z hz
      exact inj y (by simp [hy]) z (by simp [hz])

theorem flat_nodup (xs : List α) (f : α → List β)
    (each : ∀ i ∈ xs, (f i).Nodup)
    (apart : ∀ i ∈ xs, ∀ j ∈ xs, i ≠ j → ∀ x ∈ f i, ∀ y ∈ f j, x ≠ y)
    (nd : xs.Nodup) : (xs.flatMap f).Nodup := by
  induction xs with
  | nil => simp
  | cons i xs ih =>
    obtain ⟨hi, hn⟩ := List.nodup_cons.mp nd
    rw [List.flatMap_cons, List.nodup_append]
    refine ⟨each i (by simp), ?_, ?_⟩
    · apply ih
      · intro j hj; exact each j (by simp [hj])
      · intro j hj k hk
        exact apart j (by simp [hj]) k (by simp [hk])
      · exact hn
    · intro x hx y hy
      obtain ⟨j, hj, hy⟩ := List.mem_flatMap.mp hy
      have ne : i ≠ j := fun e => hi (e ▸ hj)
      exact apart i (by simp) j (by simp [hj]) ne x hx y hy

theorem exact_count (xs : List α) (f : α → List β)
    (each : ∀ i ∈ xs, (f i).Nodup)
    (apart : ∀ i ∈ xs, ∀ j ∈ xs, i ≠ j → ∀ x ∈ f i, ∀ y ∈ f j, x ≠ y)
    (nd : xs.Nodup) : (xs.flatMap f).Nodup ∧
      (xs.flatMap f).length = (xs.map fun i => (f i).length).sum :=
  ⟨flat_nodup xs f each apart nd, List.length_flatMap⟩
end FiniteImages

/-! Exact union with arbitrarily many overlapping lists. Earlier lists own
    each state. This is a specification for compressed implementations. -/
namespace ExactUnion
noncomputable section
variable {α : Type} [DecidableEq α]

def collect : List (List α) → List α
  | [] => []
  | xs :: xss => xs ++ (collect xss).filter (fun x => decide (x ∉ xs))

theorem mem_collect (x : α) (xss : List (List α)) :
    x ∈ collect xss ↔ ∃ xs ∈ xss, x ∈ xs := by
  induction xss with
  | nil => simp [collect]
  | cons xs xss ih =>
    simp only [collect, List.mem_append, List.mem_filter, decide_eq_true_eq, ih,
      List.mem_cons]
    constructor
    · rintro (h | ⟨⟨ys, hy, hx⟩, _⟩)
      · exact ⟨xs, Or.inl rfl, h⟩
      · exact ⟨ys, Or.inr hy, hx⟩
    · rintro ⟨ys, hy | hy, hx⟩
      · subst ys; exact Or.inl hx
      · by_cases h : x ∈ xs
        · exact Or.inl h
        · exact Or.inr ⟨⟨ys, hy, hx⟩, h⟩

omit [DecidableEq α] in
theorem filter_nd (p : α → Bool) (xs : List α) (nd : xs.Nodup) : (xs.filter p).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hn, hd⟩ := List.nodup_cons.mp nd
    cases hp : p x with
    | false => simpa [hp] using ih hd
    | true =>
      have h : (x :: xs.filter p).Nodup :=
        List.nodup_cons.mpr ⟨fun h => hn (List.mem_filter.mp h).1, ih hd⟩
      simpa [hp] using h

theorem collect_nd (xss : List (List α)) (nd : ∀ xs ∈ xss, xs.Nodup) :
    (collect xss).Nodup := by
  induction xss with
  | nil => simp [collect]
  | cons xs xss ih =>
    rw [collect, List.nodup_append]
    refine ⟨nd xs (by simp), filter_nd _ _ (ih ?_), ?_⟩
    · intro ys hy; exact nd ys (by simp [hy])
    · intro x hx y hy e
      have hn := (List.mem_filter.mp hy).2
      have hn' : y ∉ xs := of_decide_eq_true hn
      exact hn' (e ▸ hx)

theorem length_cons (xs : List α) (xss : List (List α)) :
    (collect (xs :: xss)).length = xs.length +
      ((collect xss).filter (fun x => decide (x ∉ xs))).length := by
  simp only [collect, List.length_append]

-- Every list contributes only states absent from the whole other union.
-- The formula remains exact in the presence of triple and higher overlaps.
theorem length_join (xs ys : List α) :
    (collect [xs, ys]).length = xs.length + (ys.filter (fun x => decide (x ∉ xs))).length := by
  simp only [collect, List.filter_nil, List.append_nil,
    List.length_append]
end
end ExactUnion

namespace TailImages.Offers
/-! Exact count for supplied finite source lists. The cross test compares a
    source in its frame with the other image pulled back through its tail. -/
def imageList {N n : Nat} (a : Offers N n) (rows : Fin N → List State) (i : Fin N) :
    List State := (rows i).map fun t => run (Symmetry.act (a.frame i) t) (a.tail i)

theorem image_count {N n : Nat} (a : Offers N n) (rows : Fin N → List State)
    (ids : List (Fin N)) (nd : ids.Nodup)
    (row_nd : ∀ i ∈ ids, (rows i).Nodup)
    (frame_inj : ∀ i ∈ ids, ∀ x ∈ rows i, ∀ y ∈ rows i,
      Symmetry.act (a.frame i) x = Symmetry.act (a.frame i) y → x = y)
    (cross : ∀ i ∈ ids, ∀ j ∈ ids, i ≠ j → ∀ x ∈ rows i, ∀ y ∈ rows j,
      Symmetry.act (a.frame i) x ≠
        run (run (Symmetry.act (a.frame j) y) (a.tail j)) (back (a.tail i))) :
    (ids.flatMap (a.imageList rows)).Nodup ∧
      (ids.flatMap (a.imageList rows)).length = (ids.map fun i => (rows i).length).sum := by
  have each : ∀ i ∈ ids, (a.imageList rows i).Nodup := by
    intro i hi
    apply FiniteImages.map_nodup _ _ (row_nd i hi)
    intro x hx y hy he
    exact frame_inj i hi x hx y hy (TailImages.run_injective _ he)
  have apart : ∀ i ∈ ids, ∀ j ∈ ids, i ≠ j → ∀ x ∈ a.imageList rows i,
      ∀ y ∈ a.imageList rows j, x ≠ y := by
    intro i hi j hj hn x hx y hy he
    obtain ⟨u, hu, eu⟩ := List.mem_map.mp hx
    obtain ⟨v, hv, ev⟩ := List.mem_map.mp hy
    have e : run (Symmetry.act (a.frame i) u) (a.tail i) =
        run (Symmetry.act (a.frame j) v) (a.tail j) := eu.trans (he.trans ev.symm)
    exact cross i hi j hj hn u hu v hv ((TailImages.push_pull _ _ _).mp e)
  refine ⟨FiniteImages.flat_nodup ids _ each apart nd, ?_⟩
  rw [List.length_flatMap]
  congr 1
  apply List.map_congr_left
  intro i hi
  simp [imageList]
end TailImages.Offers

#print axioms Images.Offers.covered
#print axioms TailImages.Offers.image_count
#print axioms FiniteImages.exact_count
#print axioms ExactUnion.collect_nd
#print axioms ExactUnion.mem_collect
#print axioms TailImages.Offers.covered
#print axioms TailImages.Offers.hit_pullback
#print axioms TailImages.Control.overlap
#print axioms Images.Offers.owner_unique
#print axioms Images.Offers.total_le
#print axioms extend_tail
#print axioms Arrivals.hit_covered
#print axioms Accounting.union_fresh
#print axioms Accounting.inclusion_exclusion
#print axioms Accounting.complement
#print axioms Arrivals.owner_exists
#print axioms Frames.same_image_iff
#print axioms Frames.normal_eq_iff
#print axioms Frames.canonical_covered
#print axioms native_canonical_covered
#print axioms conjugate_bridge
#print axioms native_stabilizer_bridge
#print axioms native_frame_bridge
#print axioms Forward.hit_covered
#print axioms Pruning.union_kept_iff
#print axioms Example.b_overlap
#print axioms Example.b_order_matters
#print axioms Example.b_dominated
#print axioms Example.disjoint
#print axioms Example.duplicate_first_owner
end Fto.Construct23.ArrivalUnion
