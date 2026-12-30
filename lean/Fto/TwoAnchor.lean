import Fto.NineLookup
import Fto.KeyOrder

namespace Fto.Physical.KeyBatch.TwoAnchor
open Sliced Algebra Coverage
set_option maxHeartbeats 3000000

def pick (v : Nat) : List Shift → Shift
  | [] => 0
  | m :: ms => if v = m.val then m else pick v ms

theorem picked {n i} (hi : i < n) (x : Nat) (ms : List Shift) :
    byte (restrictA n x ms) i = (move (pick (byte x i) ms)).val := by
  induction ms with
  | nil => exact byte_repeat hi (by decide)
  | cons m ms ih =>
    rw [restrictA, byte_choose hi (by omega),byte_repeat hi (by omega),ih,pick]
    split <;> rfl

def word (i : Nat) (xs : List Nat) : Block :=
  xs.map fun x => pick (byte x i &&& 15) (List.finRange 8)

theorem replay {n i} (hi : i < n) (s : Rows) (ws : List Nat) :
    run (lane s i) (turns (word i ws)) = lane (ws.foldl (advanceA n) s) i := by
  induction ws generalizing s with
  | nil => rfl
  | cons x xs ih =>
    have ha := ih (advanceA n s x)
    rw [advanceA, advance hi, picked hi, byte_and, byte_repeat hi (by decide),
      ite_eq_left (move _).isLt] at ha
    have eq (m : Move) : Fin.ofNat 16 m.val = m := Fin.ext (Nat.mod_eq_of_lt m.isLt)
    rw [eq] at ha
    exact ha

theorem anchored (p : Page) (h : p.goodAt 13 = true) (i : Fin p.count) :
    within (run (keyState p.ring (p.key i)) (turns (word i.val p.pairs))) 13 := by
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at h
  rw [← p.beginAt,replay i.isLt]
  exact weaken (replayBound p.batch h.2 i) h.1

structure Duo where
  main : Page
  frames : Nat
  pairs : List Nat

namespace Duo

def alt (t : Duo) : Page := {t.main with frames := t.frames, pairs := t.pairs}

def check (t : Duo) (i : Nat) : Bool :=
  NineTest.closes NineRoutes.db (back (word i t.main.pairs) ++ word i t.pairs) []

/-- Check routes in independent kernel reductions to bound memory. -/
abbrev routes (t : Duo) (start count : Nat) :=
  (List.range' start count).all t.check = true

theorem join {t : Duo} (s m n : Nat) (a : t.routes s m) (b : t.routes (s+m) n) :
    t.routes s (m+n) := by
  unfold routes at *
  rw [← List.range'_append, List.all_append, Nat.one_mul, a, b]
  rfl

def ok (t : Duo) := t.main.goodAt 13 && t.alt.goodAt 13 &&
  (List.range t.main.count).all t.check

theorem verified {t : Duo} (a : t.main.goodAt 13 = true)
    (b : t.alt.goodAt 13 = true) (r : t.routes 0 t.main.count) : t.ok = true := by
  rw [ok,a,b,List.range_eq_range']
  exact r

theorem sound (db : NineTest.Complete NineRoutes.db) {t : Duo} (h : t.ok = true)
    (i : Fin t.main.count) (w : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns w)) 22 := by
  simp only [ok,Bool.and_eq_true] at h
  have hc := List.all_eq_true.mp h.2 i.val (List.mem_range.mpr i.isLt)
  unfold check at hc
  have hq := anchored t.alt h.1.2 i
  have hp := anchored t.main h.1.1 i
  unfold turns at hp hq
  have out := NineTest.finish db hp (by
    rw [List.map_append,run_append,run_back]
    exact hq) (by simp) hc (back (word i.val t.main.pairs) ++ w)
  rw [List.map_append,run_append,run_back] at out
  exact out
end Duo

theorem allShifts (db : NineTest.Complete NineRoutes.db) {ts : List Duo}
    (ok : ts.all Duo.ok = true) {x : Entry}
    (h : x ∈ (ts.map Duo.main).flatMap Page.entries) (w : Block) :
    within (run (keyState x.1 x.2) (turns w)) 22 := by
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact Duo.sound db (List.all_eq_true.mp ok t ht) i w
end Fto.Physical.KeyBatch.TwoAnchor
