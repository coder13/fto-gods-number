import Fto.Model

/-! Serial body solving has a finite word-capacity limit. The counting theorem
below concerns move words. Applying it to puzzle bodies also requires a
separate lower bound on the number of legal bodies. -/
namespace Fto.Construct23.SerialCapacity

def face (m : Move) := m.val % 8

theorem inverse_face : ∀ m : Move, face (inverse m) = face m := by
  decide +kernel

theorem same_face : ∀ a b : Move, face a = face b → b = a ∨ b = inverse a := by
  decide +kernel

def push (a : Move) : List Move → List Move
  | [] => [a]
  | b :: w => if face a = face b then
      if a = b then inverse a :: w else w
    else a :: b :: w

def normal : List Move → List Move
  | [] => []
  | a :: w => push a (normal w)

theorem push_length (a : Move) (w : List Move) :
    (push a w).length ≤ (a :: w).length := by
  cases w with
  | nil => simp [push]
  | cons b w =>
    simp only [push]
    split
    · split <;> simp <;> omega
    · simp

theorem double_step (s : State) (a : Move) :
    step (step s a) a = step s (inverse a) := by
  have h : ∀ m i, src m (src m i) = src (inverse m) i := by decide +kernel
  funext i
  exact congrArg s (h a i)

theorem push_run (s : State) (a : Move) (w : List Move) :
    run s (push a w) = run (step s a) w := by
  cases w with
  | nil => rfl
  | cons b w =>
    by_cases h : face a = face b
    · rcases same_face a b h with e | e
      · subst b
        simp only [push, ↓reduceIte]
        change run (step s (inverse a)) w = run (step (step s a) a) w
        rw [double_step]
      · subst b
        have hn : a ≠ inverse a := by
          have : ∀ m : Move, m ≠ inverse m := by decide +kernel
          exact this a
        simp only [push, inverse_face, hn, ↓reduceIte]
        change run s w = run (step (step s a) (inverse a)) w
        rw [undo_step]
    · simp [push, h, run]

theorem normal_run (s : State) (w : List Move) : run s (normal w) = run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih =>
    change run s (push a (normal w)) = _
    rw [push_run, ih]
    rfl

theorem normal_length (w : List Move) : (normal w).length ≤ w.length := by
  induction w with
  | nil => exact Nat.le_refl _
  | cons a w ih =>
    exact Nat.le_trans (push_length a (normal w)) (Nat.succ_le_succ ih)

inductive Reduced : List Move → Prop
  | nil : Reduced []
  | one (a : Move) : Reduced [a]
  | cons {a b : Move} {w : List Move} :
      face a ≠ face b → Reduced (b :: w) → Reduced (a :: b :: w)

theorem replace_head {a b : Move} {w : List Move}
    (h : Reduced (b :: w)) (e : face a = face b) : Reduced (a :: w) := by
  cases w with
  | nil => exact Reduced.one _
  | cons c w =>
    cases h with
    | cons h _ => exact Reduced.cons (fun q => h (e.symm.trans q)) ‹_›

theorem push_reduced (a : Move) (w : List Move) (h : Reduced w) :
    Reduced (push a w) := by
  cases w with
  | nil => exact Reduced.one _
  | cons b w =>
    by_cases e : face a = face b
    · by_cases f : a = b
      · subst b
        simp only [push, ↓reduceIte]
        exact replace_head h (inverse_face a)
      · simp only [push, e, f, ↓reduceIte]
        cases h with
        | one => exact Reduced.nil
        | cons _ ht => exact ht
    · simp only [push, e, ↓reduceIte]
      exact Reduced.cons e h

theorem normal_reduced (w : List Move) : Reduced (normal w) := by
  induction w with
  | nil => exact Reduced.nil
  | cons a w ih => exact push_reduced a (normal w) ih

/-- Number of words of length at most n after a fixed preceding face. -/
def tails : Nat → Nat
  | 0 => 1
  | n+1 => 1 + tails n * 14

/-- Upper bound on the number of reduced words of length at most n. -/
def capacity : Nat → Nat
  | 0 => 1
  | n+1 => 1 + tails n * 16

def bodyCount : Nat := 32716805603328000000

theorem capacity16 : capacity 16 = 2680557954226918321 := by decide +kernel
/-- A finite enumeration with duplicates allowed. Its length bounds the
number of distinct actions represented by reduced words. -/
def choices (a : Move) : List Move :=
  (List.finRange 16).filter (fun b => face a != face b)

theorem choices_length : ∀ a, (choices a).length = 14 := by decide +kernel

def after (a : Move) : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => [] :: (choices a).flatMap (fun b => (after b n).map (b :: ·))

def words : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => [] :: (List.finRange 16).flatMap (fun b => (after b n).map (b :: ·))

private theorem flat_length {α β : Type} (l : List α) (f : α → List β) (n : Nat)
    (h : ∀ x ∈ l, (f x).length = n) :
    (l.flatMap f).length = l.length * n := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have ha := h a (by simp)
    have ht := ih (fun x hx => h x (by simp [hx]))
    simp only [List.flatMap_cons, List.length_append, ha, ht, List.length_cons,
      Nat.succ_mul]
    omega

theorem after_length (a : Move) (n : Nat) : (after a n).length = tails n := by
  induction n generalizing a with
  | zero => rfl
  | succ n ih =>
    have h := flat_length (choices a) (fun b => (after b n).map (b :: ·))
      (tails n) (by intro b hb; simp [ih])
    simp only [after, List.length_cons, h, choices_length, tails]
    omega

theorem words_length (n : Nat) : (words n).length = capacity n := by
  cases n with
  | zero => rfl
  | succ n =>
    have h := flat_length (List.finRange 16) (fun b => (after b n).map (b :: ·))
      (tails n) (by intro b hb; simp [after_length])
    simp only [words, List.length_cons, h, List.length_finRange, capacity]
    omega

theorem reduced_tail {a : Move} {w : List Move} (h : Reduced (a :: w)) :
    Reduced w := by
  cases h with
  | one => exact Reduced.nil
  | cons _ ht => exact ht

def follows (a : Move) : List Move → Prop
  | [] => True
  | b :: _ => face a ≠ face b

theorem reduced_follows {a : Move} {w : List Move} (h : Reduced (a :: w)) :
    follows a w := by
  cases h with
  | one => exact True.intro
  | cons h _ => exact h

theorem in_after (n : Nat) (a : Move) (w : List Move) (hl : w.length ≤ n)
    (hr : Reduced w) (hf : follows a w) : w ∈ after a n := by
  induction n generalizing a w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [after]
  | succ n ih =>
    cases w with
    | nil => simp [after]
    | cons b w =>
      have hb : b ∈ choices a := by
        simp only [choices, List.mem_filter, List.mem_finRange, true_and,
          bne_iff_ne]
        exact hf
      have ht : w ∈ after b n :=
        ih b w (by simp at hl; omega) (reduced_tail hr) (reduced_follows hr)
      simp only [after, List.mem_cons, List.mem_flatMap, List.mem_map]
      exact Or.inr ⟨b, hb, w, ht, rfl⟩

theorem in_words (n : Nat) (w : List Move) (hl : w.length ≤ n)
    (hr : Reduced w) : w ∈ words n := by
  cases n with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [words]
  | succ n =>
    cases w with
    | nil => simp [words]
    | cons b w =>
      have ht := in_after n b w (by simp at hl; omega)
        (reduced_tail hr) (reduced_follows hr)
      simp only [words, List.mem_cons, List.mem_flatMap, List.mem_map]
      exact Or.inr ⟨b, List.mem_finRange b, w, ht, rfl⟩

theorem normalized_in_words (n : Nat) (w : List Move) (h : w.length ≤ n) :
    normal w ∈ words n :=
  in_words n _ (Nat.le_trans (normal_length w) h) (normal_reduced w)

theorem serial_obstruction : capacity 16 * 12 < bodyCount := by decide +kernel

/-- Even allowing twelve target frames, a choice of one reduced prefix per
body cannot reach every body in sixteen turns under the stated count. -/
theorem insufficient {covered : Nat} (h : covered ≤ capacity 16 * 12) :
    covered < bodyCount := Nat.lt_of_le_of_lt h serial_obstruction

/-- Outputs of every frame and every normalized word within the budget. -/
def outputs {β : Type} (decode : Fin 12 → List Move → β) (n : Nat) : List β :=
  (List.finRange 12).flatMap (fun r => (words n).map (decode r))

theorem outputs_length {β : Type} (decode : Fin 12 → List Move → β) (n : Nat) :
    (outputs decode n).length = capacity n * 12 := by
  have h := flat_length (List.finRange 12) (fun r => (words n).map (decode r))
    (capacity n) (by intro r hr; simp [words_length])
  simpa [outputs, Nat.mul_comm] using h

/-- A decoder respecting move normalization cannot enumerate a distinct
list of more than the word capacity times the number of frames. -/
theorem coverage_bound {β : Type} (decode : Fin 12 → List Move → β)
    (equiv : ∀ r w, decode r (normal w) = decode r w)
    (bs : List β) (unique : bs.Nodup) (n : Nat)
    (covered : ∀ b ∈ bs, ∃ r w, w.length ≤ n ∧ decode r w = b) :
    bs.length ≤ capacity n * 12 := by
  have sub : bs ⊆ outputs decode n := by
    intro b hb
    obtain ⟨r, w, hw, he⟩ := covered b hb
    apply List.mem_flatMap.mpr
    refine ⟨r, List.mem_finRange r, ?_⟩
    apply List.mem_map.mpr
    exact ⟨normal w, normalized_in_words n w hw, (equiv r w).trans he⟩
  exact Nat.le_trans (unique.length_le_of_subset sub) (Nat.le_of_eq (outputs_length decode n))

theorem no_serial_cover {β : Type} (decode : Fin 12 → List Move → β)
    (equiv : ∀ r w, decode r (normal w) = decode r w)
    (bs : List β) (unique : bs.Nodup) (size : bs.length = bodyCount) :
    ¬ (∀ b ∈ bs, ∃ r w, w.length ≤ 16 ∧ decode r w = b) := by
  intro covered
  have h := coverage_bound decode equiv bs unique 16 covered
  rw [size] at h
  exact (Nat.not_lt_of_ge h) serial_obstruction

def frame (r : Fin 12) : State :=
  fun i => solved (Fin.ofNat 60 (readSite (frameRow r.val) i))

/-- The physical move action is one possible decoder. The remaining
assumption is a list of distinct legal body projections of the stated size. -/
theorem no_serial_body_cover {β : Type} (project : State → β)
    (bs : List β) (unique : bs.Nodup) (size : bs.length = bodyCount) :
    ¬ (∀ b ∈ bs, ∃ (r : Fin 12) (w : List Move),
      w.length ≤ 16 ∧ project (run (frame r) w) = b) := by
  exact no_serial_cover (fun r w => project (run (frame r) w))
    (fun r w => congrArg project (normal_run (frame r) w)) bs unique size

/-- The action on the twelve edge sites, using distinct site labels. -/
def edgeKey (w : List Move) : List Nat :=
  (List.finRange 12).map fun i => run (fun j => j.val) w (Fin.ofNat 60 (24 + i.val))

def edgeKeys : List (List Nat) := (words 2).map edgeKey

/-- A specified edge action occurs at most twice among reduced words of
length at most two. This finite check supplies the suffix multiplicity. -/
theorem edge_keys_bound : edgeKeys.all (fun k => edgeKeys.count k ≤ 2) = true := by
  decide +kernel

theorem edge_count_bound (k : List Nat) : edgeKeys.count k ≤ 2 := by
  by_cases h : k ∈ edgeKeys
  · have e := (List.all_eq_true.mp edge_keys_bound) k h
    exact of_decide_eq_true e
  · rw [List.count_eq_zero.mpr h]
    decide

/-- A filter whose accepted entries all have the same key can contain no
more entries than the multiplicity of that key. -/
theorem filter_key_bound {α β : Type} [BEq β] [LawfulBEq β]
    (ws : List α) (key : α → β) (accept : α → Bool) (k : β)
    (same : ∀ x ∈ ws, accept x = true → key x = k) :
    (ws.filter accept).length ≤ (ws.map key).count k := by
  induction ws with
  | nil => simp
  | cons a ws ih =>
    have ht := ih (fun x hx => same x (by simp [hx]))
    by_cases ha : accept a = true
    · have he := same a (by simp) ha
      simp only [List.filter_cons, ha, ↓reduceIte, List.length_cons, List.map_cons,
        he, List.count_cons_self]
      omega
    · have hf : accept a = false := Bool.eq_false_iff.mpr ha
      simp only [List.filter_cons, hf, Bool.false_eq_true, ↓reduceIte, List.map_cons]
      rw [List.count_cons]
      omega

theorem matching_edge_suffixes (accept : List Move → Bool) (k : List Nat)
    (same : ∀ w ∈ words 2, accept w = true → edgeKey w = k) :
    ((words 2).filter accept).length ≤ 2 := by
  exact Nat.le_trans (filter_key_bound (words 2) edgeKey accept k same) (edge_count_bound k)

def IsEdge (i : Site) : Prop := 24 ≤ i.val ∧ i.val < 36

def sourceWord : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (sourceWord w i)

theorem run_at (s : State) (w : List Move) (i : Site) :
    run s w i = s (sourceWord w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s m) w i = _
    exact ih (step s m)

theorem edge_src (m : Move) (i : Site) (h : IsEdge i) : IsEdge (src m i) := by
  have test : ∀ m i, 24 ≤ i.val → i.val < 36 →
      24 ≤ (src m i).val ∧ (src m i).val < 36 := by decide +kernel
  exact test m i h.1 h.2

theorem edge_source (w : List Move) (i : Site) (h : IsEdge i) :
    IsEdge (sourceWord w i) := by
  induction w with
  | nil => exact h
  | cons m w ih => exact edge_src m _ ih

/-- On an edge-injective state, matching edge results force matching
suffix actions on the individually labelled edges. -/
theorem edge_key_eq {s : State} {u v : List Move}
    (inj : ∀ i j, IsEdge i → IsEdge j → s i = s j → i = j)
    (eq : ∀ i, IsEdge i → run s u i = run s v i) :
    edgeKey u = edgeKey v := by
  have e : ∀ i, IsEdge i → sourceWord u i = sourceWord v i := by
    intro i hi
    apply inj _ _ (edge_source _ _ hi) (edge_source _ _ hi)
    simpa only [run_at] using eq i hi
  unfold edgeKey
  apply List.map_congr_left
  intro j hj
  have hi : IsEdge (Fin.ofNat 60 (24 + j.val)) := by
    have := j.isLt
    change 24 ≤ (24 + j.val) % 60 ∧ (24 + j.val) % 60 < 36
    omega
  simp only [run_at]
  exact congrArg Fin.val (e _ hi)

def edgeSite (i : Fin 12) : Site := Fin.ofNat 60 (24 + i.val)

theorem edgeSite_valid (i : Fin 12) : IsEdge (edgeSite i) := by
  have := i.isLt
  change 24 ≤ (24 + i.val) % 60 ∧ (24 + i.val) % 60 < 36
  omega

theorem edgeSite_surj (i : Site) (hi : IsEdge i) :
    ∃ j : Fin 12, edgeSite j = i := by
  refine ⟨⟨i.val - 24, by obtain ⟨_,_⟩ := hi; omega⟩, ?_⟩
  apply Fin.ext
  change (24 + (i.val - 24)) % 60 = i.val
  obtain ⟨_,_⟩ := hi
  omega

def edgeAccept (s : State) (target : Fin 12 → Nat) (w : List Move) : Bool :=
  decide (∀ i : Fin 12, run s w (edgeSite i) = target i)

theorem edge_accept_bound (s : State) (target : Fin 12 → Nat)
    (inj : ∀ i j, IsEdge i → IsEdge j → s i = s j → i = j) :
    ((words 2).filter (edgeAccept s target)).length ≤ 2 := by
  by_cases h : ∃ w ∈ words 2, edgeAccept s target w = true
  · obtain ⟨v, hv, hv'⟩ := h
    apply matching_edge_suffixes _ (edgeKey v)
    intro w hw hw'
    apply edge_key_eq inj
    intro i hi
    obtain ⟨j, rfl⟩ := edgeSite_surj i hi
    have a : ∀ j, run s w (edgeSite j) = target j := of_decide_eq_true hw'
    have b : ∀ j, run s v (edgeSite j) = target j := of_decide_eq_true hv'
    exact (a j).trans (b j).symm
  · have e : (words 2).filter (edgeAccept s target) = [] := by
      apply List.eq_nil_iff_forall_not_mem.mpr
      intro w hw
      obtain ⟨hw, ha⟩ := List.mem_filter.mp hw
      exact h ⟨w, hw, ha⟩
    rw [e]
    decide


theorem edge_suffix_bound : capacity 11 * 2 * 12 < 11520 * 369600^2 := by
  -- Avoid large recursion in multiplication by using the expanded numeral.
  change capacity 11 * 2 * 12 < 1573679923200000
  decide +kernel

private theorem flat_length_le {α β : Type} (l : List α) (f : α → List β) (n : Nat)
    (h : ∀ x ∈ l, (f x).length ≤ n) :
    (l.flatMap f).length ≤ l.length * n := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have ha := h a (by simp)
    have ht := ih (fun x hx => h x (by simp [hx]))
    simp only [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul]
    omega

theorem edge_injective_run {s : State}
    (h : ∀ i j, IsEdge i → IsEdge j → s i = s j → i = j) (w : List Move) :
    ∀ i j, IsEdge i → IsEdge j → run s w i = run s w j → i = j := by
  have si : ∀ m i j, src m i = src m j → i = j := by decide +kernel
  induction w generalizing s with
  | nil => exact h
  | cons m w ih =>
    have ht : ∀ i j, IsEdge i → IsEdge j → step s m i = step s m j → i = j := by
      intro i j hi hj he
      exact si m i j (h _ _ (edge_src m i hi) (edge_src m j hj) he)
    exact ih ht

theorem frame_edge_injective (r : Fin 12) :
    ∀ i j, IsEdge i → IsEdge j → frame r i = frame r j → i = j := by
  have h : ∀ r i j, 24 ≤ i.val → i.val < 36 → 24 ≤ j.val → j.val < 36 →
      frame r i = frame r j → i = j := by decide +kernel
  exact fun i j hi hj => h r i j hi.1 hi.2 hj.1 hj.2

/-- All full states reached with at most 13 moves from a frame and whose
edges match the given target. The split is at 11 moves. -/
def alignedOutputs (target : Fin 12 → Nat) : List State :=
  (List.finRange 12).flatMap fun r =>
    (words 11).flatMap fun u =>
      ((words 2).filter (edgeAccept (run (frame r) u) target)).map
        (fun v => run (frame r) (u ++ v))

theorem aligned_length (target : Fin 12 → Nat) :
    (alignedOutputs target).length ≤ capacity 11 * 2 * 12 := by
  have inner (r : Fin 12) (u : List Move) :
      (((words 2).filter (edgeAccept (run (frame r) u) target)).map
        (fun v => run (frame r) (u ++ v))).length ≤ 2 := by
    rw [List.length_map]
    exact edge_accept_bound _ _ (edge_injective_run (frame_edge_injective r) u)
  have mid (r : Fin 12) :
      ((words 11).flatMap fun u =>
        ((words 2).filter (edgeAccept (run (frame r) u) target)).map
          (fun v => run (frame r) (u ++ v))).length ≤ capacity 11 * 2 := by
    have h := flat_length_le (words 11) _ 2 (fun u _ => inner r u)
    rw [words_length] at h
    exact h
  have h := flat_length_le (List.finRange 12) _ (capacity 11 * 2) (fun r _ => mid r)
  rw [List.length_finRange] at h
  change (alignedOutputs target).length ≤ 12 * (capacity 11 * 2) at h
  exact Nat.le_trans h (Nat.le_of_eq (Nat.mul_comm _ _))

theorem aligned_complete (target : Fin 12 → Nat) (r : Fin 12) (w : List Move)
    (len : w.length ≤ 13)
    (aligned : ∀ i, run (frame r) w (edgeSite i) = target i) :
    run (frame r) w ∈ alignedOutputs target := by
  let u := normal (w.take 11)
  let v := normal (w.drop 11)
  have hu : u ∈ words 11 := normalized_in_words 11 _ (by
    simp only [List.length_take]; omega)
  have hv : v ∈ words 2 := normalized_in_words 2 _ (by
    simp only [List.length_drop]; omega)
  have he : run (frame r) (u ++ v) = run (frame r) w := by
    simp only [u, v, run_append, normal_run]
    rw [← run_append, List.take_append_drop]
  have ha : edgeAccept (run (frame r) u) target v = true := by
    apply decide_eq_true
    intro i
    rw [← run_append, he]
    exact aligned i
  unfold alignedOutputs
  apply List.mem_flatMap.mpr
  refine ⟨r, List.mem_finRange r, ?_⟩
  apply List.mem_flatMap.mpr
  refine ⟨u, hu, ?_⟩
  apply List.mem_map.mpr
  exact ⟨v, List.mem_filter.mpr ⟨hv, ha⟩, he⟩

/-- From a fixed edge frame, a 13-turn suffix cannot reach every
edge-aligned state if its distinct full-state fiber has the stated size. -/
theorem no_edge_suffix_cover (target : Fin 12 → Nat) (states : List State)
    (unique : states.Nodup) (size : states.length = 1573679923200000) :
    ¬ (∀ s ∈ states, ∃ r w, w.length ≤ 13 ∧ run (frame r) w = s ∧
      ∀ i, s (edgeSite i) = target i) := by
  intro covered
  have sub : states ⊆ alignedOutputs target := by
    intro s hs
    obtain ⟨r,w,hw,he,ha⟩ := covered s hs
    have h := aligned_complete target r w hw (fun i => by rw [he]; exact ha i)
    rwa [he] at h
  have h := Nat.le_trans (unique.length_le_of_subset sub) (aligned_length target)
  rw [size] at h
  exact (Nat.not_lt_of_ge h) edge_suffix_bound

def reverseWord (w : List Move) : List Move := w.reverse.map inverse

theorem reverse_length (w : List Move) : (reverseWord w).length = w.length := by
  simp [reverseWord]

theorem run_reverse (s : State) (w : List Move) :
    run (run s w) (reverseWord w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (run (step s m) w) (reverseWord (m :: w)) = s
    have e : reverseWord (m :: w) = reverseWord w ++ [inverse m] := by
      simp [reverseWord, List.reverse_cons]
    rw [e, run_append, ih]
    exact undo_step s m

theorem within_reachable {s : State} {n : Nat} (h : within s n) :
    ∃ r w, w.length ≤ n ∧ run (frame r) w = s := by
  obtain ⟨w, hw, r, he⟩ := h
  change run s w = frame r at he
  refine ⟨r, reverseWord w, ?_, ?_⟩
  · rwa [reverse_length]
  · rw [← he, run_reverse]

/-- Conditional on the size of a legal fixed-edge fiber, a 13-turn
finishing stage cannot cover every state in that fiber. -/
theorem no_edge_finish (target : Fin 12 → Nat) (states : List State)
    (unique : states.Nodup) (size : states.length = 1573679923200000) :
    ¬ (∀ s ∈ states, within s 13 ∧ ∀ i, s (edgeSite i) = target i) := by
  intro covered
  apply no_edge_suffix_cover target states unique size
  intro s hs
  obtain ⟨h, he⟩ := covered s hs
  obtain ⟨r,w,hw,hr⟩ := within_reachable h
  exact ⟨r,w,hw,hr,he⟩

#print axioms normal_run
#print axioms normal_reduced
#print axioms serial_obstruction
#print axioms no_serial_cover
#print axioms no_serial_body_cover
#print axioms edge_accept_bound
#print axioms matching_edge_suffixes
#print axioms edge_keys_bound
#print axioms edge_suffix_bound
#print axioms no_edge_suffix_cover
#print axioms no_edge_finish
end Fto.Construct23.SerialCapacity
