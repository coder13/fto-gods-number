import Fto.Orbit
import Fto.Reduction

/- The ten-label alternative. Define its direct set by the absence of a
   route meeting either budget. This permits an independently computed
   superset of exceptions and imposes no minimum-distance assumptions. -/
namespace Fto.Direct
open Atlas
def ten (j : Label) := (76929280 : Nat).testBit j.val = true

def routeOK (a : Atlas) (s : State) : Prop :=
  ∃ b j, a.marked (a.project s b) j ∧
    (a.depth (a.project s b) ≤ 9 ∨ (a.depth (a.project s b) = 10 ∧ ten j))

theorem reduction (a : Atlas) (hl : a.lifts) (hd : a.descent)
    {P : State → Prop}
    (direct : ∀ s, P s → within s 32)
    (comparison : ∀ s, legal s → ¬routeOK a s → Orbit.From P s)
    (base : a.finish (fun _ => True) 23)
    (improvement : a.finish ten 22) : upper 32 := by
  intro s hs
  by_cases h : routeOK a s
  · obtain ⟨b,j,hm,hj⟩ := h
    obtain ⟨w,hw,hq⟩ := a.route hl hd b j s hs hm
    rcases hj with h | ⟨h,hj⟩
    · exact prepend (base _ _ _ (legal_run hs w) hq trivial) (by omega)
    · exact prepend (improvement _ _ _ (legal_run hs w) hq hj) (by omega)
  · exact Orbit.expand direct _ (comparison s hs h)

-- One hexadecimal digit per move, with a leading sentinel so zeroes
-- at the end of the word are unambiguous. Unpacking is length bounded.
def unpack : Nat → Nat → List Move
  | 0, _ => []
  | k+1, n => if n < 16 then [] else Fin.ofNat 16 n :: unpack k (n >>> 4)

theorem length (k n : Nat) : (unpack k n).length ≤ k := by
  induction k generalizing n with
  | zero => simp [unpack]
  | succ k ih =>
    rw [unpack]
    split
    · simp
    · exact Nat.succ_le_succ (ih _)

structure Row where
  start : Nat
  frame : Fin 12
  path : Nat

def test (x : State) (f : Fin 12) (w : List Move) :=
  decide (∀ i : Site, run x w i = solved (Fin.ofNat 60 (readSite (frameRow f.val) i)))

theorem sound (x : State) (f : Fin 12) (w : List Move)
    (hl : w.length ≤ 32) (h : test x f w = true) : within x 32 := by
  unfold test at h
  have he := of_decide_eq_true h
  exact ⟨w,hl,f,funext he⟩

def good (r : Row) := test (readSite r.start) r.frame (unpack 32 r.path)

theorem check (r : Row) (h : good r = true) : within (readSite r.start) 32 :=
  sound (readSite r.start) r.frame (unpack 32 r.path) (length 32 r.path) h

def inputs (batches : List (List Row)) (s : State) :=
  ∃ row ∈ batches, ∃ r ∈ row, s = readSite r.start

theorem checked (bs : List (List Row)) (h : bs.all (fun row => row.all good) = true)
    (s : State) (hs : inputs bs s) : within s 32 := by
  obtain ⟨row,hr,r,hm,rfl⟩ := hs
  exact check r (List.all_eq_true.mp (List.all_eq_true.mp h row hr) r hm)

end Fto.Direct
