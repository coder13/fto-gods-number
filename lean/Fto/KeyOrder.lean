import Fto.KeyBatch

namespace Fto.Physical.KeyBatch
open Sliced Algebra

set_option maxHeartbeats 6000000

/-- Comparing two 12-entry B colourings at the first differing column. -/
def earlier (a b : Colours) : List Tip → Bool
  | [] => false
  | j :: js => if a j = b j then earlier a b js else decide (a j < b j)

theorem transCol {a b c : Colours} {js : List Tip}
    (x : earlier a b js = true) (y : earlier b c js = true) : earlier a c js = true := by
  induction js with
  | nil => contradiction
  | cons j js ih =>
    simp only [earlier] at *
    split at x <;> split at y <;> split <;> simp_all <;> omega

theorem irreflCol (a : Colours) (js : List Tip) : earlier a a js = false := by
  induction js <;> simp_all [earlier]

abbrev Entry := RingId × Colours

def before (x y : Entry) : Bool :=
  if x.1.val = y.1.val then earlier x.2 y.2 (List.finRange 12) else decide (x.1.val < y.1.val)

theorem chain {x y z : Entry} (a : before x y = true) (b : before y z = true) :
    before x z = true := by
  unfold before at *
  split at a <;> split at b <;> split
  · exact transCol a b
  all_goals simp only [decide_eq_true_eq] at *; omega

theorem different {x y : Entry} (h : before x y = true) : x ≠ y := by
  intro e
  subst y
  simp [before,irreflCol] at h

/-- Return byte one exactly on the six permitted increasing pairs.
Unrecognized unequal bytes can never provide a positive comparison. -/
def rises (n x y : Nat) :=
  let ok := ones n
  let from42 := choose ok 0 (mask n y 43)
  let from40 := choose ok from42 (mask n y 42)
  let from39 := choose ok from40 (mask n y 40)
  choose from39 (choose from40 (choose from42 0 (mask n x 42)) (mask n x 40)) (mask n x 39)

theorem rises_lt {n i : Nat} (hi : i < n) (x y : Nat)
    (h : byte (rises n x y) i = 1) : byte x i < byte y i := by
  have z : byte 0 i = 0 := by simp [byte]
  simp only [rises, byte_choose hi (by decide : 39 < 256),
    byte_choose hi (by decide : 40 < 256), byte_choose hi (by decide : 42 < 256),
    byte_choose hi (by decide : 43 < 256), z] at h
  repeat' split at h
  all_goals omega

theorem nextByte (x i : Nat) : byte (x >>> 8) i = byte x (i+1) := by
  rw [byte,byte,← Nat.shiftRight_add,show 8+8*i=8*(i+1) by omega]

namespace Page

def readKey (p : Page) (i : Nat) : Colours := fun j => byte (p.colours.getD j.val 0) i
def entry (p : Page) (i : Nat) : Entry := (p.ring,p.readKey i)
def entries (p : Page) := (List.finRange p.count).map fun i => p.entry i.val

def sweep (p : Page) (n : Nat) : List Tip → Nat
  | [] => 0
  | j :: js =>
    let x := p.colours.getD j.val 0
    let y := x >>> 8
    choose (p.sweep n js) (rises n x y) (mask n (x ^^^ y) 0)

theorem swept {p : Page} {n i : Nat} (hi : i < n) (js : List Tip)
    (h : byte (p.sweep n js) i = 1) : earlier (p.readKey i) (p.readKey (i+1)) js = true := by
  have eqZero (x y : Nat) : x ^^^ y = 0 ↔ x = y := by
    constructor
    · intro e
      simpa [Nat.xor_assoc] using congrArg (fun z => z ^^^ y) e
    · rintro rfl; simp
  induction js with
  | nil => simp [sweep,byte] at h
  | cons j js ih =>
    rw [sweep, byte_choose hi (by decide), byte_xor, nextByte] at h
    simp only [eqZero] at h
    rw [earlier]
    split at h
    · rw [ite_eq_left (show p.readKey i j = p.readKey (i+1) j from ‹_›)]
      exact ih h
    · have a := rises_lt hi _ _ h
      rw [nextByte] at a
      rw [ite_eq_right (show p.readKey i j ≠ p.readKey (i+1) j from ‹_›)]
      exact decide_eq_true a

def ordered (p : Page) := p.sweep (p.count-1) (List.finRange 12) == ones (p.count-1)

theorem increasing {p : Page} (ok : p.ordered = true) (i j : Nat) (hj : j < p.count)
    (hij : i < j) : before (p.entry i) (p.entry j) = true := by
  have adj (k : Nat) (hk : k+1 < p.count) : before (p.entry k) (p.entry (k+1)) = true := by
    simp only [entry,before,↓reduceIte]
    apply swept (n := p.count-1) (by omega)
    rw [beq_iff_eq.mp ok]
    simpa using (byte_repeat (n := p.count-1) (i := k) (by omega) (by decide : 1 < 256))
  induction j with
  | zero => omega
  | succ j ih =>
    by_cases h : i = j
    · subst i; exact adj j hj
    · exact chain (ih (by omega) (by omega)) (adj j hj)

theorem inside {p : Page} (ok : p.ordered = true) : p.entries.Nodup := by
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_map.mpr
  exact (List.pairwise_lt_finRange p.count).imp fun {i j} h =>
    different (increasing ok _ _ j.isLt h)

def prior (p q : Page) : Bool := before (p.entry (p.count-1)) (q.entry 0)

theorem apart {p q : Page} (hp : p.ordered = true) (hq : q.ordered = true)
    (h : p.prior q = true) : ∀ x ∈ p.entries, ∀ y ∈ q.entries, x ≠ y := by
  intro x hx y hy
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hx
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp hy
  have first : before (p.entry i.val) (q.entry 0) = true := by
    by_cases hi : i.val = p.count-1
    · rw [hi]; exact h
    · exact chain (increasing hp _ _ (by omega) (by omega)) h
  apply different
  by_cases hj : j.val = 0
  · rw [hj]; exact first
  · exact chain first (increasing hq _ _ j.isLt (by omega))
end Page

theorem distinct {ps : List Page} (ok : ps.all Page.ordered = true)
    (h : ps.Pairwise (fun a b => a.prior b = true)) : (ps.flatMap Page.entries).Nodup := by
  have ord := List.all_eq_true.mp ok
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_flatMap.mpr
  exact ⟨fun p hp => Page.inside (ord p hp),
    h.imp_of_mem fun {a b} ha hb h' => Page.apart (ord a ha) (ord b hb) h'⟩

end Fto.Physical.KeyBatch
