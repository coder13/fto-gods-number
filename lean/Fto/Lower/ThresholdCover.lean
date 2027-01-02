import Fto.Lower.OrbitMulti

/-! Incremental positive evidence. A nonzero byte denotes a proved row.
The old proof and each new batch may overlap. Only the selected rows of
each patch are compared. Active outputs must identify actual replayed
lanes, even if a proposed routing network routes into padding. -/
namespace Fto.Lower.ThresholdCover
open Sliced OrbitBatch OrbitMulti

def Covered (n : Nat) (r : Rows) (m : Nat) :=
  ∀ i : Fin n, byte m i.val ≠ 0 → within (lane r i.val) 23

def gaps (n m : Nat) := choose (ones n) 0 (mask n m 0)

private theorem one {i n : Nat} (h : i < n) : byte (ones n) i = 1 := by
  simpa only [Nat.mul_one] using byte_repeat h (by decide : 1 < 256)

private theorem zero (i : Nat) : byte 0 i = 0 := by simp [byte]

variable {n m k : Nat} {r : Rows}

theorem empty (n : Nat) (r : Rows) : Covered n r 0 :=
  fun i h => False.elim (h (zero i.val))

theorem merge (old : Covered n r m) (extra : Covered n r k) :
    Covered n r (m ||| k) := by
  intro i h
  by_cases a : byte m i.val = 0
  · apply extra
    simp only [byte,Nat.shiftRight_or_distrib,show 256 = 2^8 from rfl,
      Nat.or_mod_two_pow] at h
    change byte m i.val ||| byte k i.val ≠ 0 at h
    simpa only [a,Nat.zero_or] using h
  · exact old i a

theorem finish (old : Covered n r m) (extra : Covered n r (gaps n m)) :
    ∀ i : Fin n, within (lane r i.val) 23 := by
  intro i
  by_cases a : byte m i.val = 0
  · apply extra
    rw [gaps,byte_choose i.isLt (by decide),ite_eq_left a,one i.isLt]
    decide
  · exact old i a

/-- One common expansion network for every site. In increasing destination
order, each source j moves by a nondecreasing displacement. The bits of
those displacements may be applied high first. Correctness of the checks
below requires no assumption on the submitted shifts or selectors. -/
abbrev Shift := Nat × Nat

def expand (n : Nat) (w : List Shift) (x : Nat) :=
  w.foldl (fun y a => choose y (y <<< (8*a.1)) (mask n a.2 0)) x

def restrict (n m x : Nat) := choose 0 x (mask n m 0)

def Fits (n m count : Nat) (w : List Shift) : Prop :=
  restrict n m (expand n w (ones count)) = restrict n m (ones n)

def Agrees (sites n m : Nat) (w : List Shift) (r compact : Rows) : Prop :=
  ∀ p : Fin sites, restrict n m (expand n w (compact p.val)) = restrict n m (r p.val)

private theorem shifted (x i d : Nat) :
    byte (x <<< (8*d)) i = if d ≤ i then byte x (i-d) else 0 := by
  split
  · obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le ‹d ≤ i›
    simp only [byte,Nat.mul_add,Nat.shiftRight_add,Nat.add_sub_cancel_left]
    simp only [Nat.shiftRight_eq_div_pow,Nat.shiftLeft_eq,
      Nat.mul_div_cancel _ (Nat.two_pow_pos _)]
  · apply Nat.eq_of_testBit_eq
    intro j
    simp only [byte,show 256 = 2^8 from rfl,Nat.testBit_mod_two_pow,
      Nat.testBit_shiftRight,Nat.testBit_shiftLeft,Nat.zero_testBit]
    by_cases h : j < 8
    · simp [h,show ¬ 8*d ≤ 8*i+j by omega]
    · simp [h]

private theorem source (w : List Shift) (i : Fin n) :
    (∀ x, byte (expand n w x) i.val = 0) ∨
    ∃ j : Fin n, ∀ x, byte (expand n w x) i.val = byte x j.val := by
  induction w with
  | nil => exact .inr ⟨i,fun _ => rfl⟩
  | cons a w ih =>
    have eq (x) : expand n (a::w) x =
        expand n w (choose x (x <<< (8*a.1)) (mask n a.2 0)) := rfl
    rcases ih with h|⟨j,h⟩
    · exact .inl (fun x => by rw [eq,h])
    -- Only positions at or below the requested output can be read.
    simp only [eq,h,byte_choose j.isLt (by decide : 0 < 256),shifted]
    by_cases hm : byte a.2 j.val = 0
    · exact .inr ⟨j,fun _ => by rw [ite_eq_left hm]⟩
    by_cases hd : a.1 ≤ j.val
    · exact .inr ⟨⟨j.val-a.1,by omega⟩,fun _ => by rw [ite_eq_right hm,ite_eq_left hd]⟩
    · exact .inl (fun _ => by rw [ite_eq_right hm,ite_eq_right hd])
private theorem selected {x y : Nat} (i : Fin n) (hi : byte m i.val ≠ 0)
    (eq : restrict n m x = restrict n m y) : byte x i.val = byte y i.val := by
  have h := congrArg (fun z => byte z i.val) eq
  simpa only [restrict,byte_choose i.isLt (by decide : 0 < 256),ite_eq_right hi] using h

private theorem past {i count : Nat} (h : count ≤ i) : byte (ones count) i = 0 := by
  have bound : ones count < 2^(8*i) := by
    unfold ones
    rw [Nat.shiftLeft_eq,Nat.one_mul]
    have := Nat.two_pow_pos (8*count)
    apply Nat.lt_of_lt_of_le _ (Nat.pow_le_pow_right (by decide : 0 < 2)
      (by omega : 8*count ≤ 8*i))
    omega
  simp [byte,Nat.shiftRight_eq_div_pow,Nat.div_eq_of_lt bound]

/-- Place arbitrary compact columns into selected lanes. The marker
column guarantees a common, nonpadding source for all sites. -/
theorem placement {w : List Shift} {sites count : Nat} {compact : Rows}
    (fits : Fits n m count w) (agrees : Agrees sites n m w r compact)
    (i : Fin n) (hi : byte m i.val ≠ 0) :
    ∃ j : Fin count, ∀ p : Nat, p < sites → byte (compact p) j.val = byte (r p) i.val := by
  have live := (selected i hi fits).trans (one i.isLt)
  rcases source w i with h|⟨j,h⟩
  · rw [h] at live
    contradiction
  rw [h] at live
  have hj : j.val < count := by
    apply Nat.lt_of_not_ge
    intro le
    exact absurd ((past le).symm.trans live) (by decide)
  refine ⟨⟨j.val,hj⟩,?_⟩
  intro p hp
  exact (h _).symm.trans (selected i hi (agrees ⟨p,hp⟩))

theorem replay {b : Batch} (length : b.words.length ≤ 23) (good : Sliced.good b = true)
    (j : Fin b.count) : within (lane b.start j.val) 23 := by
  simp only [Sliced.good,Bool.and_eq_true,decide_eq_true_eq] at good
  exact weaken (replayBound b good.2 j) length

/-- A packed batch can mix arbitrary corners, palettes and bodies.
Ignored positions need no new solution and need not match the batch. -/
theorem patch {b : Batch} {w : List Shift}
    (fits : Fits n m b.count w) (agrees : Agrees 60 n m w r b.start)
    (len : b.words.length ≤ 23) (good : Sliced.good b = true) :
    Covered n r m := by
  intro i hi
  obtain ⟨j,hj⟩ := placement fits agrees i hi
  have e : lane b.start j.val = lane r i.val := funext fun p => hj p.val p.isLt
  rw [← e]
  exact replay len good j

theorem close {b : Batch} {w : List Shift}
    (prior : Covered n r m)
    (fits : Fits n (gaps n m) b.count w) (agrees : Agrees 60 n (gaps n m) w r b.start)
    (len : b.words.length ≤ 23) (good : Sliced.good b = true) :
    ∀ i : Fin n, within (lane r i.val) 23 :=
  finish prior (patch fits agrees len good)

/-- Reuse a single sparse assignment for all palettes sharing the same
requested corner positions. Only 24 columns are checked, once. -/
structure Pattern (n : Nat) (r : Rows) (m : Nat) where
  count : Nat
  compact : Rows
  valid : ∃ w, Fits n m count w ∧ Agrees 24 n m w r compact

def Pattern.batch (p : Pattern n r m) (base : State) (frames : Nat) (words : List Nat) :
    Batch := ⟨p.count,starts base p.count p.compact,frames,words⟩

/-- A single checked replay can supply many independent proofs. -/
def Hits (count : Nat) (columns : Rows) :=
  ∀ i : Fin count, within (lane columns i.val) 23

theorem checked {b : Batch} (len : b.words.length ≤ 23) (good : Sliced.good b = true) :
    Hits b.count b.start := replay len good

/-- A contiguous segment may refer to any body, plan or palette. The
segment is compared in bulk, once per site rather than once per lane. -/
def Window (deck : Rows) (offset count : Nat) (part : Rows) : Prop :=
  ∀ p : Site, (deck p.val >>> (8*offset)) % 256^count = part p.val

theorem window {deck part : Rows} {offset : Nat} (hits : Hits n deck)
    (bound : offset + k ≤ n) (eq : Window deck offset k part) : Hits k part := by
  intro i
  let j : Fin n := ⟨offset+i.val,by omega⟩
  have e : lane part i.val = lane deck j.val := by
    funext p
    unfold lane
    rw [← eq p]
    have low (x : Nat) : byte (x % 256^k) i.val = byte x i.val := by
      apply Nat.eq_of_testBit_eq
      intro b
      simp only [byte,show 256 = 2^8 from rfl,← Nat.pow_mul,
        Nat.testBit_mod_two_pow,Nat.testBit_shiftRight]
      by_cases h : b < 8
      · simp [h] <;> omega
      · simp [h]
    rw [low]
    simp only [j,byte,← Nat.shiftRight_add,Nat.mul_add]
  rw [e]
  exact hits j

theorem Pattern.apply (p : Pattern n r m) {base : State}
    (bound : ∀ i, base i < 60) (hits : Hits p.count (starts base p.count p.compact)) :
    Covered n (starts base n r) m := by
  obtain ⟨w,fits,agrees⟩ := p.valid
  intro i hi
  obtain ⟨j,hj⟩ := placement fits agrees i hi
  have e : lane (starts base p.count p.compact) j.val = lane (starts base n r) i.val := by
    funext a
    by_cases h : a.val < 24
    · simp only [lane,starts,h,↓reduceIte,hj _ h]
    · have lt : base (Fin.ofNat 60 a.val) < 256 := Nat.lt_trans (bound _) (by decide)
      simp only [lane,starts,h,↓reduceIte,byte_repeat i.isLt lt,byte_repeat j.isLt lt]
  rw [← e]
  exact hits j

theorem Pattern.cover (p : Pattern n r m) {base : State} {frames : Nat} {words : List Nat}
    (bound : ∀ i, base i < 60) (len : words.length ≤ 23)
    (good : Sliced.good (p.batch base frames words) = true) :
    Covered n (starts base n r) m :=
  p.apply bound (checked len good)

/-- Reuse the plan for any proof of all representative lanes. -/
theorem allRows (plan : Plan) {base : State}
    (bound : ∀ i, base i < 60) (stable : Stable base plan.actions)
    (hits : Hits plan.size (starts base plan.size plan.reps))
    {s : State} (hs : legal s) (hb : Fibre.sameBase s base) : within s 23 := by
  obtain ⟨_,routed⟩ := plan.coverage
  exact OrbitBatch.family bound stable plan.small routed hits hs hb

/-- Discharge all 11,520 legal corner positions from a prior partial
proof plus a compact replay of the missing representatives only. -/
theorem family (plan : Plan) {base : State} {frames : Nat} {words : List Nat}
    (bound : ∀ i, base i < 60) (stable : Stable base plan.actions)
    (prior : Covered plan.size (starts base plan.size plan.reps) m)
    (p : Pattern plan.size plan.reps (gaps plan.size m))
    (len : words.length ≤ 23) (good : Sliced.good (p.batch base frames words) = true)
    {s : State} (hs : legal s) (hb : Fibre.sameBase s base) : within s 23 :=
  allRows plan bound stable (finish prior (p.cover bound len good)) hs hb

/-- Only one global Hits proof is needed for all family updates, even
when the numbers and locations of missing representatives differ. -/
theorem familyWindow (plan : Plan) {base : State} {offset : Nat} {deck : Rows}
    (bound : ∀ i, base i < 60) (stable : Stable base plan.actions)
    (prior : Covered plan.size (starts base plan.size plan.reps) m)
    (p : Pattern plan.size plan.reps (gaps plan.size m))
    (hits : Hits n deck) (fits : offset+p.count ≤ n)
    (eq : Window deck offset p.count (starts base p.count p.compact))
    {s : State} (hs : legal s) (hb : Fibre.sameBase s base) : within s 23 :=
  allRows plan bound stable (finish prior (p.apply bound (window hits fits eq))) hs hb

#print axioms familyWindow
#print axioms close
#print axioms family
end Fto.Lower.ThresholdCover
