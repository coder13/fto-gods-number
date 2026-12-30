import Fto.DeepUniform
import Fto.HA

namespace Fto.Physical.DeepUniform
open Algebra Uniform Refinement Projection

/-- Rust's corner_inverse stores the inverse of the tip pullback. Allow
the table and the shell certificate to enumerate corners independently. -/
def SpansCorners (t : Table) : Prop :=
  ∀ j : Shell.Index, ∃ c, ∀ i, Shell.perm j (t.cornerInv c i) = i

def pullAt (ci : Gather) (i : Tip) : Tip :=
  ((List.finRange 12).find? (fun k => ci k == i)).getD 0

theorem pullAt_eq {ci p : Gather} (h : ∀ i, p (ci i) = i)
    (inj : ∀ x y, p x = p y → x = y) (i : Tip) : pullAt ci i = p i := by
  unfold pullAt
  cases eq : (List.finRange 12).find? (fun k => ci k == i) with
  | none =>
    exact False.elim ((List.find?_eq_none.mp eq) _ (List.mem_finRange (p i))
      (beq_iff_eq.mpr (inj _ _ (h _))))
  | some k =>
    have hk := List.find?_some eq
    exact (h k).symm.trans (congrArg p (beq_iff_eq.mp hk))

theorem pullbacks {t : Table} (span : SpansCorners t) (w : List Shift) :
    ∃ c, pullAt (t.cornerInv c) = cWord w := by
  obtain ⟨j,hj⟩ := Shell.represented HA.valid w
  obtain ⟨c,hc⟩ := span j
  rw [hj] at hc
  refine ⟨c,funext (pullAt_eq hc ?_)⟩
  clear hc hj j
  induction w with
  | nil => exact fun _ _ h => h
  | cons m w ih =>
    intro x y he
    apply ih
    have e := congrArg (corner (inverse (move m))) he
    simpa only [cWord,Function.comp_apply,Algebra.turn,corner_inv'] using e

/-- The low 24 positions each encode a tip and a sticker row. -/
def sticker (q : Site) := Fin.ofNat 3 ((0x55aa55 >>> q.val) % 2)
def tip (q : Site) := Fin.ofNat 12 ((0x5225b88b7711aa4490096336 >>> (4*q.val)) % 16)
def bTip (q : Site) := Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48)

def start (u : State) : Start := fun x ci e q =>
  if q.val < 24 then solved (tipSite (sticker q) (pullAt ci (tip q)))
  else if edge q then OneSide.shift u e q
  else if centre true q then x (bTip q)
  else u q

theorem decodes {t : Table} (span : SpansCorners t) (reach : ∀ s, framed s → legal s)
    (u : State) : Decodes u t (start u) := by
  intro e v hv ha he
  have hf := toFrame hv
  obtain ⟨a,_,_,hc⟩ := matchCorners hf e
  obtain ⟨c,hp⟩ := pullbacks span a
  have eq : start u (bColours v) (t.cornerInv c) e = v := by
    have cornerIx : ∀ q : Site, q.val < 24 → tipSite (sticker q) (tip q) = q := by decide +kernel
    have bIx : ∀ q : Site, centre true q → tipSite 2 (bTip q) = q := by decide +kernel
    have other : ∀ q : Site, ¬q.val < 24 → ¬edge q → ¬centre true q → centre false q := by
      decide +kernel
    funext q
    unfold start
    split
    · rename_i hq
      rw [hp,← tips a solved,cornerIx q hq]
      exact hc q hq
    split
    · exact he q ‹_›
    split
    · rw [bColours,Function.comp_apply,bIx q ‹_›]
    exact ha q (other q ‹_› ‹_› ‹_›)
  refine ⟨bColours v,c,e,?_⟩
  dsimp only
  rw [eq]
  exact ⟨reach v hf,.start rfl⟩

end Fto.Physical.DeepUniform
