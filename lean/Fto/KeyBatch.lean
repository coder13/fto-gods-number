import Fto.ColourKeys
import Fto.Sliced

namespace Fto.Physical.KeyBatch
open Sliced Algebra Projection Coverage

set_option maxHeartbeats 12000000

/-- Restrict one packed column to the eight A turns. Even malformed
instruction bytes choose an A turn (zero by default). -/
def restrictA (n x : Nat) : List Shift → Nat
  | [] => ones n * (move 0).val
  | m :: ms => choose (ones n * (move m).val) (restrictA n x ms) (mask n x m.val)

theorem readA {n i} (hi : i < n) (x : Nat) (ms : List Shift) :
    ∃ m : Shift, byte (restrictA n x ms) i = (move m).val := by
  induction ms with
  | nil => exact ⟨0,byte_repeat hi (by decide)⟩
  | cons m ms ih =>
    rw [restrictA, byte_choose hi (by omega)]
    split
    · exact ⟨m,byte_repeat hi (by omega)⟩
    · exact ih

def advanceA (n : Nat) (s : Rows) (x : Nat) :=
  turn n s (restrictA n (x &&& (ones n * 15)) (List.finRange 8))

theorem replayA {n i} (hi : i < n) (s : Rows) (ws : List Nat) :
    ∃ a : Block, run (lane s i) (turns a) = lane (ws.foldl (advanceA n) s) i := by
  induction ws generalizing s with
  | nil => exact ⟨[],rfl⟩
  | cons x xs ih =>
    obtain ⟨a,ha⟩ := ih (advanceA n s x)
    obtain ⟨m,hm⟩ := readA hi (x &&& (ones n * 15)) (List.finRange 8)
    rw [advanceA, advance hi, hm, ite_eq_left (move m).isLt] at ha
    rw [show Fin.ofNat 16 (move m).val = move m from Fin.ext (Nat.mod_eq_of_lt (move m).isLt)] at ha
    exact ⟨m::a,ha⟩

structure Page where
  ring : RingId
  count : Nat
  colours : Array Nat
  frames : Nat
  pairs : List Nat

namespace Page

def key (p : Page) (i : Fin p.count) : Colours :=
  fun j => byte (p.colours.getD j.val 0) i.val

def start (p : Page) : Rows := fun j =>
  let q := Fin.ofNat 60 j
  if q.val < 24 then ones p.count * solved q else
  if centre true q then
    p.colours.getD ((Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48)).val) 0
  else ones p.count * ringState p.ring q

def batch (p : Page) : Batch :=
  ⟨p.count, p.pairs.foldl (advanceA p.count) p.start, p.frames,
   p.pairs.map fun x => (x >>> 4) &&& (ones p.count * 15)⟩

def goodAt (p : Page) (n : Nat) : Bool :=
  decide (p.batch.words.length ≤ n) && decide (∀ q : Site,
    p.batch.words.foldl (turn p.batch.count) p.batch.start q.val =
      Sliced.target p.batch.count p.batch.frames q 12)

def good (p : Page) := p.goodAt 11

private theorem ringSmall : ∀ k i, ringState k i < 256 := by decide +kernel

theorem beginAt (p : Page) (i : Fin p.count) :
    lane p.start i.val = keyState p.ring (p.key i) := by
  funext q
  change byte (p.start q.val) i.val = _
  simp only [start,keyState,show Fin.ofNat 60 q.val = q from Fin.ext (Nat.mod_eq_of_lt q.isLt)]
  split
  · exact byte_repeat i.isLt ((by decide +kernel : ∀ i, solved i < 256) q)
  · split
    · rfl
    · exact byte_repeat i.isLt (ringSmall p.ring q)

theorem anchor {n : Nat} (p : Page) (ok : p.goodAt n = true) (i : Fin p.count) :
    ∃ a : Block, within (run (keyState p.ring (p.key i)) (turns a)) n := by
  simp only [goodAt,Bool.and_eq_true,decide_eq_true_eq] at ok
  have h := weaken (replayBound p.batch ok.2 i) ok.1
  obtain ⟨a,ha⟩ := replayA i.isLt p.start p.pairs
  rw [beginAt] at ha
  change within (lane (p.pairs.foldl (advanceA p.count) p.start) i.val) n at h
  rw [← ha] at h
  exact ⟨a,h⟩

/-- At cost twelve only the 32 relative offsets of Shell.tails can fail. -/
theorem sparse (p : Page) (ok : p.goodAt 12 = true) (i : Fin p.count) :
    ∃ a : Block, ∀ w : Block, Shell.isTail (back a ++ w) ∨
        within (run (keyState p.ring (p.key i)) (turns w)) 22 := by
  obtain ⟨a,h⟩ := p.anchor ok i
  refine ⟨a,fun w => ?_⟩
  have ans := HA.sparseAnchor _ h (back a ++ w)
  rw [List.map_append,run_append] at ans
  unfold turns at ans
  rw [run_back] at ans
  exact ans

/-- Each verified lane covers an entire right orbit. No assertion about
the enumeration order or the number of different keys is needed. -/
theorem sound (p : Page) (ok : p.good = true) (i : Fin p.count) (w : Block) :
    within (run (keyState p.ring (p.key i)) (turns w)) 22 := by
  obtain ⟨a,h⟩ := p.anchor ok i
  have ans := HA.oneAnchor _ h (back a ++ w)
  rw [List.map_append,run_append] at ans
  unfold turns at ans
  rw [run_back] at ans
  exact ans

end Page
end Fto.Physical.KeyBatch
