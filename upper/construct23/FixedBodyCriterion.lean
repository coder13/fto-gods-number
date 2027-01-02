import Fto.Lower.LegalCornerIndex
import Fto.Sliced
import Fto.Lower.GlobalFamily
import Fto.FamilyCertificate
import Fto.CornerRows

/-! A fixed-body coverage obligation can be discharged on the finite
physical corner catalogue. No independence of arbitrary corner and body
assignments is assumed. -/
namespace Fto.Construct23.FixedBodyCriterion
open Fto Fto.Fibre

def obligations (body : State) (n : Nat) : Prop :=
  ∀ i : Fin 11520, legal (join body (corner i)) → within (join body (corner i)) n

theorem reconstruct {s body : State} {i : Fin 11520}
    (hb : sameBase s body) (hc : sameCorners s (corner i)) :
    s = join body (corner i) := by
  funext p
  unfold join
  split
  · rename_i hp
    exact hc p hp
  · rename_i hp
    exact hb p (by omega)

/-- Only legal joins need certificates. The corner table is exhaustive for
legal states, while the base is held fixed in the physical frame. -/
theorem exactCriterion (body : State) (n : Nat) :
    obligations body n ↔ ∀ s : State, legal s → sameBase s body → within s n := by
  constructor
  · intro h s hs hb
    obtain ⟨i,hi⟩ := Lower.LegalCornerIndex.legal_index hs
    have e := reconstruct hb hi
    rw [e] at hs ⊢
    exact h i hs
  · intro h i hi
    apply h _ hi
    intro p hp
    unfold join
    have hn : ¬ p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- A certified subbank removes exactly its indexed obligations. The rest
may be handled by any other construction, with no assumption of disjoint
physical words or a free symmetry action. -/
theorem residualCriterion (body : State) (n : Nat) (done : Fin 11520 → Prop)
    (bank : ∀ i, done i → legal (join body (corner i)) → within (join body (corner i)) n) :
    (∀ i, ¬ done i → legal (join body (corner i)) → within (join body (corner i)) n) ↔
      ∀ s : State, legal s → sameBase s body → within s n := by
  classical
  rw [← exactCriterion]
  constructor
  · intro residual i hi
    by_cases h : done i
    · exact bank i h hi
    · exact residual i h hi
  · intro all i _ hi
    exact all i hi

/-- A packed batch certifies its actual lanes at the requested budget. -/
def checked (b : Sliced.Batch) (n : Nat) : Prop :=
  Sliced.good b = true ∧ b.words.length ≤ n

theorem laneCovered {b : Sliced.Batch} {n : Nat} (h : checked b n)
    (i : Fin b.count) : within (Sliced.lane b.start i.val) n := by
  have hg := h.1
  simp only [Sliced.good, Bool.and_eq_true, decide_eq_true_eq] at hg
  exact weaken (Sliced.replayBound b hg.2 i) h.2

/-- Membership is by full physical state equality. Different batches may
overlap, and no lane is assumed to be a legal join. -/
def inBatches (bs : List Sliced.Batch) (s : State) : Prop :=
  ∃ b ∈ bs, ∃ i : Fin b.count, Sliced.lane b.start i.val = s

theorem batchesCovered {bs : List Sliced.Batch} {n : Nat}
    (h : ∀ b ∈ bs, checked b n) {s : State} (hs : inBatches bs s) :
    within s n := by
  obtain ⟨b,hb,i,hi⟩ := hs
  rw [← hi]
  exact laneCovered (h b hb) i

/-- Combining packed receipts with arbitrary residual certificates yields
coverage of every legal state in this physical body. -/
theorem packedResidual (body : State) (n : Nat) (bs : List Sliced.Batch)
    (h : ∀ b ∈ bs, checked b n) :
    (∀ i : Fin 11520, legal (join body (corner i)) →
      ¬ inBatches bs (join body (corner i)) → within (join body (corner i)) n) →
    ∀ s : State, legal s → sameBase s body → within s n := by
  intro residual
  apply (residualCriterion body n (fun i => inBatches bs (join body (corner i)))
    (fun i hi _ => batchesCovered h hi)).mp
  intro i hi hl
  exact residual i hl hi

/-- The exact residual of a prior corner mask and a new physical bank.
    A false bit is an obligation, never a proof of impossibility. -/
def missing (body : State) (mask : Nat) (bs : List Sliced.Batch)
    (i : Fin 11520) : Prop :=
  mask.testBit i.val = false ∧ ¬ inBatches bs (join body (corner i))

/-- A finite panel of centre patterns at a fixed edge can share one
    certificate interface. Masks must come with physical soundness proofs.
    Batches may overlap the mask or each other. -/
theorem panelCriterion {m : Nat} (body : Fin m → State) (mask : Fin m → Nat)
    (bs : Fin m → List Sliced.Batch) (n : Nat)
    (prior : ∀ j i, (mask j).testBit i.val = true →
      legal (join (body j) (corner i)) → within (join (body j) (corner i)) n)
    (new : ∀ j b, b ∈ bs j → checked b n) :
    (∀ j i, missing (body j) (mask j) (bs j) i →
      legal (join (body j) (corner i)) → within (join (body j) (corner i)) n) ↔
    ∀ j s, legal s → sameBase s (body j) → within s n := by
  classical
  constructor
  · intro rest j
    apply (exactCriterion (body j) n).1
    intro i hi
    cases h : (mask j).testBit i.val with
    | true => exact prior j i h hi
    | false =>
      by_cases hit : inBatches (bs j) (join (body j) (corner i))
      · exact batchesCovered (new j) hit
      · exact rest j i ⟨h,hit⟩ hi
  · intro all j i _ hi
    apply all j _ hi
    intro p hp
    unfold join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- The packed lane convention used by the physical family exporter is
    exactly the join used by the residual criterion. -/
theorem packedFamilyLane (body : State) (bound : ∀ p, body p < 60)
    (i : Fin 11520) :
    Sliced.lane (Lower.GlobalFamily.rows body) i.val = join body (corner i) :=
  Lower.GlobalFamily.lane_eq body bound i

/-- A sparse packed batch, with its actual catalogue indices. The alignment
    proof prevents a valid replay for the wrong body or corner being credited. -/
structure RankBatch (body : State) (n : Nat) where
  batch : Sliced.Batch
  valid : checked batch n
  rank : Fin batch.count → Fin 11520
  aligned : ∀ i, Sliced.lane batch.start i.val = join body (corner (rank i))

def rankHit {body : State} {n : Nat} (bs : List (RankBatch body n))
    (i : Fin 11520) : Prop := ∃ b ∈ bs, ∃ k, b.rank k = i

theorem rankCovered {body : State} {n : Nat} {bs : List (RankBatch body n)}
    {i : Fin 11520} (h : rankHit bs i) : within (join body (corner i)) n := by
  obtain ⟨b, _, k, rfl⟩ := h
  rw [← b.aligned k]
  exact laneCovered b.valid k

def rankMissing {body : State} {n : Nat} (mask : Nat)
    (bs : List (RankBatch body n)) (i : Fin 11520) : Prop :=
  mask.testBit i.val = false ∧ ¬rankHit bs i

/-- Exact residual obligations for a panel of sparse, physically aligned
    batches. An external census mask requires its own soundness proof. -/
theorem rankPanelCriterion {m : Nat} (body : Fin m → State) (mask : Fin m → Nat)
    (bs : (j : Fin m) → List (RankBatch (body j) 23))
    (prior : ∀ j i, (mask j).testBit i.val = true →
      legal (join (body j) (corner i)) → within (join (body j) (corner i)) 23) :
    (∀ j i, rankMissing (mask j) (bs j) i → legal (join (body j) (corner i)) →
      within (join (body j) (corner i)) 23) ↔
    ∀ j s, legal s → sameBase s (body j) → within s 23 := by
  classical
  constructor
  · intro rest j
    apply (exactCriterion (body j) 23).1
    intro i hi
    cases h : (mask j).testBit i.val with
    | true => exact prior j i h hi
    | false =>
      by_cases hit : rankHit (bs j) i
      · exact rankCovered hit
      · exact rest j i ⟨h,hit⟩ hi
  · intro all j i _ hi
    apply all j _ hi
    intro p hp
    unfold join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- A contiguous slice with exactly `n` lanes, including short chunks. -/
def startsN (body : State) (offset n : Nat) : Sliced.Rows := fun p =>
  if p < 24 then (Fibre.cornerRows p >>> (8*offset)) % 256^n
  else Sliced.ones n * body (Fin.ofNat 60 p)

private theorem byte_low {n x i : Nat} (hi : i < n) :
    Sliced.byte (x % 256^n) i = Sliced.byte x i := by
  apply Nat.eq_of_testBit_eq
  intro j
  simp only [Sliced.byte, show 256 = 2^8 from rfl, ← Nat.pow_mul,
    Nat.testBit_mod_two_pow, Nat.testBit_shiftRight]
  by_cases hj : j < 8
  · simp [hj] <;> omega
  · simp [hj]

private theorem byte_shift (x i o : Nat) :
    Sliced.byte (x >>> (8*o)) i = Sliced.byte x (o+i) := by
  simp only [Sliced.byte, ← Nat.shiftRight_add, Nat.mul_add, Nat.add_comm (8*o) (8*i)]

theorem startsN_lane (body : State) (bound : ∀ p, body p < 256)
    (offset n : Nat) (i : Fin n) (hi : offset + i.val < 11520) :
    Sliced.lane (startsN body offset n) i.val = join body (corner ⟨offset+i.val,hi⟩) := by
  funext p
  by_cases h : p.val < 24
  · simp only [Sliced.lane, startsN, h, ↓reduceIte, join, corner]
    rw [byte_low i.isLt, byte_shift]
  · simp only [Sliced.lane, startsN, h, ↓reduceIte, join]
    have e : Fin.ofNat 60 p.val = p := Fin.ext (Nat.mod_eq_of_lt p.isLt)
    rw [e, Sliced.byte_repeat i.isLt (bound p)]

/-- Contiguous chunks avoid a separate alignment computation for every
    corner. The existing packed corner table supplies the alignment. -/
structure RangeBatch (body : State) (n : Nat) where
  offset : Nat
  batch : Sliced.Batch
  valid : checked batch n
  start_eq : batch.start = startsN body offset batch.count
  count_le : batch.count ≤ 256
  end_le : offset + batch.count ≤ 11520
  bound : ∀ p, body p < 256

def rangeHit {body : State} {n : Nat} (bs : List (RangeBatch body n))
    (i : Fin 11520) : Prop :=
  ∃ b ∈ bs, b.offset ≤ i.val ∧ i.val < b.offset + b.batch.count

theorem rangeCovered {body : State} {n : Nat} {bs : List (RangeBatch body n)}
    {i : Fin 11520} (h : rangeHit bs i) : within (join body (corner i)) n := by
  obtain ⟨b, _, hlo, hhi⟩ := h
  let k : Fin b.batch.count := ⟨i.val - b.offset, by omega⟩
  have ek : (⟨b.offset+k.val, by have := b.end_le; have := k.isLt; omega⟩ : Fin 11520) = i := by
    apply Fin.ext
    dsimp [k]
    omega
  have laneEq := startsN_lane body b.bound b.offset b.batch.count k
    (by have := b.end_le; have := k.isLt; omega)
  rw [ek, ← b.start_eq] at laneEq
  have hit := laneCovered b.valid k
  rwa [laneEq] at hit

def rangeMissing {body : State} {n : Nat} (mask : Nat)
    (bs : List (RangeBatch body n)) (i : Fin 11520) : Prop :=
  mask.testBit i.val = false ∧ ¬rangeHit bs i

theorem rangeCriterion (body : State) (mask : Nat) (bs : List (RangeBatch body 23))
    (prior : ∀ i, mask.testBit i.val = true →
      legal (join body (corner i)) → within (join body (corner i)) 23) :
    (∀ i, rangeMissing mask bs i → legal (join body (corner i)) →
      within (join body (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body → within s 23 := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body 23).1
    intro i hi
    cases h : mask.testBit i.val with
    | true => exact prior i h hi
    | false =>
      by_cases hit : rangeHit bs i
      · exact rangeCovered hit
      · exact rest i ⟨h,hit⟩ hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- The plan records physical contiguous ranges only. Agreement with a
    checked batch list is an explicit premise, so a native mask cannot
    silently certify a physical state. -/
def rangeShape {body : State} {n : Nat} (bs : List (RangeBatch body n)) :
    List (Nat × Nat) := bs.map (fun b => (b.offset, b.batch.count))

theorem rangeHit_shape {body : State} {n : Nat} (bs : List (RangeBatch body n))
    (i : Fin 11520) :
    rangeHit bs i ↔ ∃ x ∈ rangeShape bs, x.1 ≤ i.val ∧ i.val < x.1+x.2 := by
  constructor
  · rintro ⟨b,hb,lo,hi⟩
    exact ⟨(b.offset,b.batch.count), List.mem_map.mpr ⟨b,hb,rfl⟩, lo,hi⟩
  · rintro ⟨x,hx,lo,hi⟩
    obtain ⟨b,hb,rfl⟩ := List.mem_map.mp hx
    exact ⟨b,hb,lo,hi⟩

theorem plannedCriterion (body : State) (bs : List (RangeBatch body 23))
    (holes : List Nat)
    (exactHoles : ∀ i : Fin 11520, ¬ rangeHit bs i ↔ i.val ∈ holes) :
    (∀ i : Fin 11520, i.val ∈ holes → legal (join body (corner i)) →
      within (join body (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body → within s 23 := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body 23).1
    intro i hi
    by_cases h : rangeHit bs i
    · exact rangeCovered h
    · exact rest i ((exactHoles i).1 h) hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- Extend a checked range bank by individually certified ranks. The
    partition premise prevents a missing rank from being silently dropped. -/
theorem deltaCriterion (body : State) (bs : List (RangeBatch body 23))
    (old added remaining : List Nat)
    (oldExact : ∀ i : Fin 11520, ¬ rangeHit bs i ↔ i.val ∈ old)
    (split : ∀ k ∈ old, k ∈ added ∨ k ∈ remaining)
    (delta : ∀ i : Fin 11520, i.val ∈ added → legal (join body (corner i)) →
      within (join body (corner i)) 23) :
    (∀ i : Fin 11520, i.val ∈ remaining → legal (join body (corner i)) →
      within (join body (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body → within s 23 := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body 23).1
    intro i hi
    by_cases h : rangeHit bs i
    · exact rangeCovered h
    · rcases split i.val ((oldExact i).1 h) with ha|hr
      · exact delta i ha hi
      · exact rest i hr hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- Distinct physical bases give disjoint fixed-base state sets. This
    statement prices raw physical states and does not assert orbit freeness. -/
theorem panelDisjoint {m : Nat} (body : Fin m → State)
    (apart : ∀ i j, i ≠ j → ¬ sameBase (body i) (body j))
    {s : State} {i j : Fin m}
    (hi : sameBase s (body i)) (hj : sameBase s (body j)) : i = j := by
  classical
  by_cases e : i = j
  · exact e
  · exact False.elim (apart i j e (fun p hp => (hi p hp).symm.trans (hj p hp)))

#print axioms panelCriterion
#print axioms panelDisjoint
#print axioms packedFamilyLane
#print axioms rankPanelCriterion
#print axioms deltaCriterion
#print axioms plannedCriterion
#print axioms rangeHit_shape
#print axioms rangeCriterion
#print axioms packedResidual
#print axioms exactCriterion
#print axioms residualCriterion
end Fto.Construct23.FixedBodyCriterion
