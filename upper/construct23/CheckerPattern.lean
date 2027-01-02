import Fto.Model

/-! Physical projection for checkerboard fan accounting. The tracked
    coordinates are the 12 edges and the 12 B-centre sites. -/
namespace Fto.Construct23.CheckerPattern
open Fto

def bFace (i : Fin 4) : Nat := #[3,4,6,7][i.val]!
def site (i : Fin 24) : Site :=
  if i.val < 12 then Fin.ofNat 60 (24 + i.val)
  else Fin.ofNat 60 (36 + 3 * bFace (Fin.ofNat 4 ((i.val - 12) / 3)) + (i.val - 12) % 3)
def key (s : State) : Fin 24 → Nat := fun i => s (site i)

theorem site_injective : Function.Injective site := by
  have h : ∀ i j : Fin 24, site i = site j → i = j := by decide +kernel
  exact h

-- Every physical turn permutes the tracked sites as a set.
theorem closed : ∀ (m : Move) (i : Fin 24), ∃ j : Fin 24, src m (site i) = site j := by
  decide +kernel

theorem key_step {s t : State} (h : key s = key t) (m : Move) :
    key (step s m) = key (step t m) := by
  funext i
  obtain ⟨j, hj⟩ := closed m i
  change s (src m (site i)) = t (src m (site i))
  rw [hj]
  exact congrFun h j

theorem key_run {s t : State} (h : key s = key t) (w : List Move) :
    key (run s w) = key (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih => exact ih (key_step h m)

def back : List Move → List Move
  | [] => []
  | m :: w => back w ++ [inverse m]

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
  have ii : ∀ m : Move, inverse (inverse m) = m := by decide +kernel
  induction u with
  | nil => rfl
  | cons m u ih => simp [back, back_append, ih, ii]

theorem undo_right (s : State) (w : List Move) : run (run s (back w)) w = s := by
  simpa only [back_back] using undo s (back w)

theorem key_run_iff (s t : State) (w : List Move) :
    key (run s w) = key (run t w) ↔ key s = key t := by
  constructor
  · intro h
    have e := key_run h (back w)
    simpa only [undo] using e
  · intro h; exact key_run h w

/-- Compare offers with different final words by transporting one back.
    Equality of keys is necessary for full-state overlap. -/
theorem cross_key (s t : State) (u v : List Move) :
    key (run s u) = key (run t v) ↔ key s = key (run (run t v) (back u)) := by
  constructor
  · intro h
    have e := key_run h (back u)
    simpa only [undo] using e
  · intro h
    have e := key_run h u
    rw [undo_right] at e
    exact e

theorem separate {s t : State} (h : key s ≠ key t) : s ≠ t := by
  intro e
  exact h (congrArg key e)

/-! On B-only words the B-centre action is exactly four independent
    rotations of triples. Other sites can still move. -/
def bs (f : Fin 4) (j : Fin 3) : Site := Fin.ofNat 60 (36 + 3 * bFace f + j.val)
def bm (f : Fin 4) (rev : Bool) : Move := Fin.ofNat 16 (bFace f + if rev then 8 else 0)
def shift (f g : Fin 4) (rev : Bool) : Fin 3 :=
  if f = g then (if rev then 1 else 2) else 0

theorem b_turn : ∀ (f g : Fin 4) (rev : Bool) (j : Fin 3),
    src (bm f rev) (bs g j) = bs g (j + shift f g rev) := by
  decide +kernel

-- The four B faces also partition the twelve edges into disjoint triples.
def be (f : Fin 4) (j : Fin 3) : Site :=
  Fin.ofNat 60 (#[#[29,35,31], #[24,33,27], #[25,34,26], #[28,32,30]][f.val]![j.val]!)

theorem be_cover : ∀ i : Fin 12, ∃ f : Fin 4, ∃ j : Fin 3, be f j = Fin.ofNat 60 (24+i.val) := by
  decide +kernel

theorem be_turn : ∀ (f g : Fin 4) (rev : Bool) (j : Fin 3),
    src (bm f rev) (be g j) = be g (j + shift f g rev) := by decide +kernel

def offset : List (Fin 4 × Bool) → Fin 4 → Fin 3
  | [], _ => 0
  | (f, rev) :: w, g => shift f g rev + offset w g

def bWord (w : List (Fin 4 × Bool)) : List Move := w.map fun p => bm p.1 p.2

theorem b_word (s : State) (w : List (Fin 4 × Bool)) (f : Fin 4) (j : Fin 3) :
    run s (bWord w) (bs f j) = s (bs f (j + offset w f)) := by
  induction w generalizing s j with
  | nil => simp [bWord, offset, run]
  | cons p w ih =>
    rcases p with ⟨g, rev⟩
    change run (step s (bm g rev)) (bWord w) (bs f j) = _
    rw [ih]
    change s (src (bm g rev) (bs f (j + offset w f))) = _
    rw [b_turn]
    have e : (j + offset w f) + shift g f rev = j + (shift g f rev + offset w f) := by
      apply Fin.ext
      simp only [Fin.val_add]
      omega
    simp only [offset, e]

theorem b_edge_word (s : State) (w : List (Fin 4 × Bool)) (f : Fin 4) (j : Fin 3) :
    run s (bWord w) (be f j) = s (be f (j + offset w f)) := by
  induction w generalizing s j with
  | nil => simp [bWord, offset, run]
  | cons p w ih =>
    rcases p with ⟨g, rev⟩
    change run (step s (bm g rev)) (bWord w) (be f j) = _
    rw [ih]
    change s (src (bm g rev) (be f (j + offset w f))) = _
    rw [be_turn]
    have e : (j + offset w f) + shift g f rev = j + (shift g f rev + offset w f) := by
      apply Fin.ext
      simp only [Fin.val_add]
      omega
    simp only [offset, e]

theorem zero_b_edges (s : State) (w : List (Fin 4 × Bool))
    (h : ∀ f, offset w f = 0) (i : Fin 12) :
    run s (bWord w) (Fin.ofNat 60 (24+i.val)) = s (Fin.ofNat 60 (24+i.val)) := by
  obtain ⟨f, j, e⟩ := be_cover i
  rw [← e, b_edge_word, h, Fin.add_zero]

def bPattern (s : State) : Fin 4 → Fin 3 → Nat := fun f j => s (bs f j)

theorem b_pattern_transport (s : State) (w : List (Fin 4 × Bool)) :
    bPattern (run s (bWord w)) = fun f j => bPattern s f (j + offset w f) := by
  funext f j
  exact b_word s w f j

theorem b_pattern_core (s : State) (k : List Move) (w : List (Fin 4 × Bool))
    (fixes : bPattern (run s k) = bPattern s) :
    bPattern (run s (k ++ bWord w)) = fun f j => bPattern s f (j + offset w f) := by
  rw [run_append, b_pattern_transport, fixes]

theorem b_pattern_separate {s t : State} (h : bPattern s ≠ bPattern t) : s ≠ t := by
  intro e
  exact h (congrArg bPattern e)

theorem same_b_pattern (s : State) (u v : List (Fin 4 × Bool))
    (h : ∀ f, offset u f = offset v f) (f : Fin 4) (j : Fin 3) :
    run s (bWord u) (bs f j) = run s (bWord v) (bs f j) := by
  rw [b_word, b_word, h]

theorem zero_b_pattern (s : State) (w : List (Fin 4 × Bool))
    (h : ∀ f, offset w f = 0) (f : Fin 4) (j : Fin 3) :
    run s (bWord w) (bs f j) = s (bs f j) := by
  rw [b_word, h, Fin.add_zero]

theorem offset_append (u v : List (Fin 4 × Bool)) (f : Fin 4) :
    offset (u ++ v) f = offset u f + offset v f := by
  induction u with
  | nil => simp [offset]
  | cons p u ih =>
    rcases p with ⟨g, rev⟩
    change shift g f rev + offset (u ++ v) f =
      (shift g f rev + offset u f) + offset v f
    rw [ih]
    apply Fin.ext
    simp only [Fin.val_add]
    omega

def bBack : List (Fin 4 × Bool) → List (Fin 4 × Bool)
  | [] => []
  | (f, rev) :: w => bBack w ++ [(f, !rev)]

theorem bBack_length (w : List (Fin 4 × Bool)) : (bBack w).length = w.length := by
  induction w with
  | nil => rfl
  | cons p w ih =>
    rcases p with ⟨f, rev⟩
    simp [bBack, List.length_append, ih]

theorem bWord_length (w : List (Fin 4 × Bool)) : (bWord w).length = w.length := by
  simp [bWord]

theorem bWord_append (u v : List (Fin 4 × Bool)) :
    bWord (u ++ v) = bWord u ++ bWord v := by simp [bWord]

theorem bm_inverse : ∀ (f : Fin 4) (rev : Bool),
    bm f (!rev) = inverse (bm f rev) := by decide +kernel

theorem b_undo (s : State) (w : List (Fin 4 × Bool)) :
    run (run s (bWord w)) (bWord (bBack w)) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons p w ih =>
    rcases p with ⟨f, rev⟩
    change run (run (step s (bm f rev)) (bWord w))
      (bWord (bBack w ++ [(f, !rev)])) = s
    rw [bWord_append, run_append, ih]
    change step (step s (bm f rev)) (bm f (!rev)) = s
    rw [bm_inverse]
    exact undo_step s (bm f rev)

theorem shift_inverse : ∀ (f g : Fin 4) (rev : Bool),
    shift f g rev + shift f g (!rev) = 0 := by decide +kernel

theorem offset_bBack (w : List (Fin 4 × Bool)) (f : Fin 4) :
    offset (bBack w) f + offset w f = 0 := by
  induction w with
  | nil => rfl
  | cons p w ih =>
    rcases p with ⟨g, rev⟩
    change offset (bBack w ++ [(g, !rev)]) f + (shift g f rev + offset w f) = 0
    rw [offset_append]
    change (offset (bBack w) f + (shift g f (!rev) + 0)) +
      (shift g f rev + offset w f) = 0
    have hs := shift_inverse g f rev
    apply Fin.ext
    have hi := congrArg Fin.val ih
    have hh := congrArg Fin.val hs
    simp only [Fin.val_add, Fin.val_zero] at *
    omega

def commutator (u v : List (Fin 4 × Bool)) := u ++ v ++ bBack u ++ bBack v

theorem commutator_length (u v : List (Fin 4 × Bool)) :
    (bWord (commutator u v)).length = 2 * u.length + 2 * v.length := by
  simp only [bWord_length, commutator, List.length_append, bBack_length]
  omega

theorem commutator_zero (u v : List (Fin 4 × Bool)) (f : Fin 4) :
    offset (commutator u v) f = 0 := by
  simp only [commutator, offset_append]
  have hu := congrArg Fin.val (offset_bBack u f)
  have hv := congrArg Fin.val (offset_bBack v f)
  apply Fin.ext
  simp only [Fin.val_add, Fin.val_zero] at *
  omega

theorem commutator_fixes_centres (s : State) (u v : List (Fin 4 × Bool)) :
    bPattern (run s (bWord (commutator u v))) = bPattern s := by
  funext f j
  change run s (bWord (commutator u v)) (bs f j) = s (bs f j)
  exact zero_b_pattern s _ (commutator_zero u v) f j

theorem commutator_fixes_edges (s : State) (u v : List (Fin 4 × Bool)) (i : Fin 12) :
    run s (bWord (commutator u v)) (Fin.ofNat 60 (24+i.val)) = s (Fin.ofNat 60 (24+i.val)) :=
  zero_b_edges s _ (commutator_zero u v) i

def conjugate (u v : List (Fin 4 × Bool)) := u ++ v ++ bBack u

theorem conjugate_length (u v : List (Fin 4 × Bool)) :
    (bWord (conjugate u v)).length = 2 * u.length + v.length := by
  simp only [bWord_length, conjugate, List.length_append, bBack_length]
  omega

theorem conjugate_zero (u v : List (Fin 4 × Bool)) (hv : ∀ f, offset v f = 0) :
    ∀ f, offset (conjugate u v) f = 0 := by
  intro f
  simp only [conjugate, offset_append, hv]
  have h := congrArg Fin.val (offset_bBack u f)
  apply Fin.ext
  simp only [Fin.val_add, Fin.val_zero] at *
  omega

theorem conjugate_fixes_centres (s : State) (u v : List (Fin 4 × Bool))
    (hv : ∀ f, offset v f = 0) : bPattern (run s (bWord (conjugate u v))) = bPattern s := by
  funext f j
  change run s (bWord (conjugate u v)) (bs f j) = s (bs f j)
  exact zero_b_pattern s _ (conjugate_zero u v hv) f j

theorem conjugate_fixes_edges (s : State) (u v : List (Fin 4 × Bool))
    (hv : ∀ f, offset v f = 0) (i : Fin 12) :
    run s (bWord (conjugate u v)) (Fin.ofNat 60 (24+i.val)) = s (Fin.ofNat 60 (24+i.val)) :=
  zero_b_edges s _ (conjugate_zero u v hv) i

def digit (f : Fin 4) (d : Fin 3) : List (Fin 4 × Bool) :=
  if d = 0 then [] else if d = 1 then [(f, true)] else [(f, false)]

theorem digit_offset : ∀ (f g : Fin 4) (d : Fin 3),
    offset (digit f d) g = if f = g then d else 0 := by decide +kernel

def encode (d : Fin 4 → Fin 3) :=
  digit 0 (d 0) ++ digit 1 (d 1) ++ digit 2 (d 2) ++ digit 3 (d 3)

theorem offset_encode (d : Fin 4 → Fin 3) (f : Fin 4) : offset (encode d) f = d f := by
  have cases' : ∀ f : Fin 4, f = 0 ∨ f = 1 ∨ f = 2 ∨ f = 3 := by decide +kernel
  rcases cases' f with h | h | h | h <;> subst f <;>
    simp [encode, offset_append, digit_offset]

theorem bs_injective : ∀ (f : Fin 4) (j k : Fin 3), bs f j = bs f k → j = k := by
  decide +kernel

theorem be_injective : ∀ (f : Fin 4) (j k : Fin 3), be f j = be f k → j = k := by
  decide +kernel

theorem edge_pattern_iff (u v : List (Fin 4 × Bool)) :
    (∀ f j, run (fun i : Site => i.val) (bWord u) (be f j) =
      run (fun i : Site => i.val) (bWord v) (be f j)) ↔
      ∀ f, offset u f = offset v f := by
  constructor
  · intro h f
    have e := h f 0
    rw [b_edge_word, b_edge_word] at e
    simp only [Fin.zero_add] at e
    apply be_injective f
    exact Fin.ext e
  · intro h f j
    rw [b_edge_word, b_edge_word, h]

/-- On labelled sites, the four trits distinguish exactly the B-centre
    permutations. This is independent of corner and edge actions. -/
theorem pattern_iff (u v : List (Fin 4 × Bool)) :
    (∀ f j, run (fun i : Site => i.val) (bWord u) (bs f j) =
      run (fun i : Site => i.val) (bWord v) (bs f j)) ↔
      ∀ f, offset u f = offset v f := by
  constructor
  · intro h f
    have e := h f 0
    rw [b_word, b_word] at e
    simp only [Fin.zero_add] at e
    apply bs_injective f
    exact Fin.ext e
  · intro h f j
    exact same_b_pattern _ u v h f j

#print axioms closed
#print axioms key_run_iff
#print axioms cross_key
#print axioms b_word
#print axioms b_edge_word
#print axioms commutator_fixes_edges
#print axioms b_pattern_core
#print axioms zero_b_pattern
#print axioms offset_encode
#print axioms pattern_iff
#print axioms edge_pattern_iff
#print axioms b_undo
#print axioms commutator_fixes_centres
#print axioms conjugate_fixes_centres
#print axioms conjugate_fixes_edges
#print axioms commutator_length
#print axioms conjugate_length
end Fto.Construct23.CheckerPattern
