import MixedRoute
import FixedBodyCriterion

/-! Costed unions in a common physical frame. A transporter acts on the
    complete destination, never just the projected key. -/
namespace Fto.Construct23.AlignedCostedUnion
open Fto Fto.Construct23.FixedBodyCriterion

private theorem labels {s : State} {n : Nat} (h : within s n) : ∀ i, s i < 60 := by
  obtain ⟨w,hlen,hg⟩ := h
  clear hlen n
  induction w generalizing s with
  | nil =>
    change goal s at hg
    obtain ⟨r, rfl⟩ := hg
    have hsol : ∀ i, solved i < 60 := by decide +kernel
    exact fun _ => hsol _
  | cons m w ih =>
    intro i
    have ht := ih (s := step s m) hg (src (inverse m) i)
    change step (step s m) (inverse m) i < 60 at ht
    rwa [undo_step] at ht

structure Receipt where
  start : State
  head : List Move
  tail : List Move
  frame : Symmetry.Index

namespace Receipt
def dest (r : Receipt) : State :=
  Symmetry.act r.frame (run (run r.start r.head) r.tail)

def valid (r : Receipt) (n : Nat) : Prop :=
  goal r.start ∧ r.head.length + r.tail.length ≤ n

theorem covered {r : Receipt} {n : Nat} (h : r.valid n) : within r.dest n := by
  obtain ⟨hs,hc⟩ := h
  have hw : within (run (run r.start r.head) r.tail) n := by
    refine ⟨Fto.Construct23.ArrivalUnion.back (r.head ++ r.tail), ?_, ?_⟩
    · simpa only [Fto.Construct23.ArrivalUnion.back_length, List.length_append] using hc
    · have e : run r.start (r.head ++ r.tail) = run (run r.start r.head) r.tail :=
        run_append _ _ _
      rw [← e, Fto.Construct23.ArrivalUnion.undo]
      exact hs
  exact Symmetry.expand (labels hw) hw r.frame
end Receipt

def hit (rs : List Receipt) (n : Nat) (s : State) : Prop :=
  ∃ r ∈ rs, r.valid n ∧ r.dest = s

theorem hit_covered {rs : List Receipt} {n : Nat} {s : State}
    (h : hit rs n s) : within s n := by
  obtain ⟨r,_,hv,he⟩ := h
  rw [← he]
  exact r.covered hv

def missing (body : State) (old : Fin 11520 → Prop)
    (rs : List Receipt) (n : Nat) (i : Fin 11520) : Prop :=
  ¬ old i ∧ ¬ hit rs n (Fto.Fibre.join body (Fto.Fibre.corner i))

/-- An exact residual criterion. The same normalized key alone is never
    sufficient: hit requires equality after the supplied full transporter. -/
theorem criterion (body : State) (old : Fin 11520 → Prop)
    (rs : List Receipt) (n : Nat)
    (prior : ∀ i, old i → legal (Fto.Fibre.join body (Fto.Fibre.corner i)) →
      within (Fto.Fibre.join body (Fto.Fibre.corner i)) n) :
    (∀ i, missing body old rs n i →
      legal (Fto.Fibre.join body (Fto.Fibre.corner i)) →
      within (Fto.Fibre.join body (Fto.Fibre.corner i)) n) ↔
    ∀ s, legal s → Fto.Fibre.sameBase s body → within s n := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body n).1
    intro i hi
    by_cases ho : old i
    · exact prior i ho hi
    · by_cases hh : hit rs n (Fto.Fibre.join body (Fto.Fibre.corner i))
      · exact hit_covered hh
      · exact rest i ⟨ho,hh⟩ hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold Fto.Fibre.join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- First owner for an indexed receipt family. Stabilizers may give several
    transporters for one destination. Membership uses equality of states. -/
def owner {N : Nat} (rs : Fin N → Receipt) (n : Nat)
    (i : Fin N) (s : State) : Prop :=
  (rs i).valid n ∧ (rs i).dest = s ∧
    ∀ j : Fin N, j.val < i.val → ¬ ((rs j).valid n ∧ (rs j).dest = s)

theorem owner_unique {N n : Nat} {rs : Fin N → Receipt} {s : State}
    {i j : Fin N} (hi : owner rs n i s) (hj : owner rs n j s) : i = j := by
  apply Fin.ext
  apply Classical.byContradiction
  intro h
  rcases Nat.lt_or_gt_of_ne h with h | h
  · exact hj.2.2 i h ⟨hi.1,hi.2.1⟩
  · exact hi.2.2 j h ⟨hj.1,hj.2.1⟩

theorem owner_exists {N n : Nat} {rs : Fin N → Receipt} {s : State}
    (h : ∃ i, (rs i).valid n ∧ (rs i).dest = s) :
    ∃ i, owner rs n i s := by
  classical
  have aux : ∀ v : Nat, ∀ i : Fin N, i.val = v →
      (rs i).valid n → (rs i).dest = s → ∃ j, owner rs n j s := by
    intro v
    induction v using Nat.strongRecOn with
    | ind v ih =>
      intro i hv hi he
      by_cases earlier : ∃ j : Fin N, j.val < i.val ∧
          (rs j).valid n ∧ (rs j).dest = s
      · obtain ⟨j,hj,hv',he'⟩ := earlier
        exact ih j.val (hv ▸ hj) j rfl hv' he'
      · refine ⟨i,hi,he,?_⟩
        intro j hj hh
        exact earlier ⟨j,hj,hh⟩
  obtain ⟨i,hi,he⟩ := h
  exact aux i.val i rfl hi he

/-- For nonfree actions the orbit is the image of the transporters, and
    equal images are identified by the stabilizer relation. -/
theorem transporter_collision (f : Fto.Construct23.ArrivalUnion.Frames Symmetry.Index)
    (s : State) (g h : Symmetry.Index) :
    f.act g s = f.act h s ↔ f.stab s (f.mul (f.inv h) g) :=
  f.same_image_iff s g h

#print axioms Receipt.covered
#print axioms criterion
#print axioms owner_unique
#print axioms owner_exists
#print axioms transporter_collision
end Fto.Construct23.AlignedCostedUnion
