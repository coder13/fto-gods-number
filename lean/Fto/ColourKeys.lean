import Fto.RingProof
import Fto.Multi

namespace Fto.Physical
open Algebra Coverage Projection

abbrev Colours := Tip → Nat
def bList := (List.finRange 12).map (tipSite 2)
def bColours (s : State) : Colours := s ∘ tipSite 2
def balanced (b : Colours) :=
  List.Perm ((List.finRange 12).map b) [39,39,39,40,40,40,42,42,42,43,43,43]

set_option maxHeartbeats 5000000

theorem balancedB {s : State} (h : framed s) : balanced (bColours s) := by
  have g : ∀ r, (bList.map (Orbit.frame r)).Perm [39,39,39,40,40,40,42,42,42,43,43,43] := by
    decide +kernel
  have p : ∀ m, (bList.map (src m)).Perm bList := by decide +kernel
  obtain ⟨r,w,rfl⟩ := h
  have perm (v : Word) (t : State) : (bList.map (run t v)).Perm (bList.map t) := by
    induction v generalizing t with
    | nil => exact .refl _
    | cons m v ih =>
      refine (ih (step t m)).trans ?_
      have h' := (p m).map t
      rw [List.map_map] at h'
      exact h'
  have result := (perm w (Orbit.frame r)).trans (g r)
  rw [bList,List.map_map] at result
  exact result

def keyState (k : RingId) (b : Colours) : State := fun q =>
  if q.val < 24 then solved q else if centre true q then
    b (Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48))
  else ringState k q

theorem decodeKey {k s} (h : baseKey k s) : keyState k (bColours s) = s := by
  have classify : ∀ q : Site, 24 ≤ q.val → ¬centre true q →
      ∃ r f i, q = ringSite r f i := by decide +kernel
  have ix : ∀ q : Site, centre true q →
      tipSite 2 (Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48)) = q := by
    decide +kernel
  funext q
  unfold keyState
  split
  · exact (h.2.1 q ‹_›).symm
  · split
    · rename_i hc
      rw [bColours,Function.comp_apply,ix q hc]
    · rename_i hq hc
      obtain ⟨r,f,i,rfl⟩ := classify q (by omega) hc
      exact (h.2.2 r f i).symm

def KeyFinishes := ∀ k b, balanced b → Covers k (keyState k b)

theorem keyed (f : KeyFinishes) : RingFinishes := by
  intro k s h
  have h' := f k _ (balancedB h.1)
  rwa [decodeKey h] at h'

theorem key32 (h : Entrances) (f : KeyFinishes) : upper 32 := ring32 h (keyed f)

/-- Each anchor can be recorded relative to a key. At short offsets
    certify 22 turns. The other offsets allow one more turn. -/
def ValidAt (s : State) (n : Nat) (db : List Pair.Ball) :=
  ∀ a ∈ db, ∃ l, within (run s (turns a.1)) l ∧ a.2.val + l ≤ n

theorem coverByMasks {k s} (db : Edge → List Pair.Ball)
    (ok : ∀ e, ValidAt s (allowance k e) (db e))
    (residual : ∀ c e, (Multi.intersection c (db e)).testBit e.val = true →
      ∀ t, Multi.AtShift s (c,e) t → within t (allowance k e)) :
    Covers k s := by
  intro u _
  obtain ⟨c,hc⟩ := Shell.represented HA.valid u
  have ht := Multi.realizes s (c,eWord u) u hc.symm rfl
  by_cases hm : (Multi.intersection c (db (eWord u))).testBit (eWord u).val = true
  · exact residual _ _ hm _ ht
  rw [Multi.intersectionBit] at hm
  apply Classical.byContradiction
  intro bad
  apply hm
  intro a ha
  cases hit : (Pair.net c a.1).testBit (Shell.addr a.2.val (eWord u)) with
  | false => rfl
  | true =>
    obtain ⟨n,hn,hcost⟩ := ok _ a ha
    obtain ⟨w,hl,hc',he⟩ := Pair.fromBall HA.valid a.1 c a.2 (eWord u) hit
    have eq := Multi.unique ht (Multi.realizes s (c,eWord u) (a.1 ++ w) hc' he)
    rw [turns,turns,List.map_append,run_append] at eq
    apply False.elim
    apply bad
    rw [turns,eq]
    exact weaken (Shell.via _ hn w (k := a.2.val) ⟨w,hl,rfl,rfl⟩) (by omega)

end Fto.Physical
