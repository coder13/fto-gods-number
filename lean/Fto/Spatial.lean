import Fto.Mixed

namespace Fto.Spatial
open Fibre Physical Mixed

set_option maxHeartbeats 4000000

abbrev Row := Fin 11520

/-- Every word induces a single routing of the corner table, independent
of the edges and centres. Closure suffices even if table rows repeat. -/
theorem routing (w : List Move) :
    ∃ dest : Row → Row, ∀ b i,
      run (join b (corner i)) w = join (run b w) (corner (dest i)) := by
  induction w with
  | nil => exact ⟨id, fun _ _ => rfl⟩
  | cons m w ih =>
    obtain ⟨d,hd⟩ := ih
    have next (i : Row) : ∃ j, sameCorners (step (corner i) m) (corner j) := by
      obtain ⟨_,⟨j,rfl⟩,h⟩ := table.closed _ ⟨i,rfl⟩ m
      exact ⟨j,h⟩
    refine ⟨fun i => d (Classical.choose (next i)),fun b i => ?_⟩
    have stable : ∀ a (p : Site), (src a p).val < 24 ↔ p.val < 24 := by decide +kernel
    have eq : step (join b (corner i)) m =
        join (step b m) (corner (Classical.choose (next i))) := by
      funext p
      simp only [step,join,stable]
      split
      · exact Classical.choose_spec (next i) p ‹_›
      · rfl
    change run (step (join b (corner i)) m) w = _
    rw [eq]
    exact hd _ _

/-- A destination mask only needs to certify the rows that it marks.
Different input rows may use different words. -/
structure Route (b : State) (n : Nat) where
  word : List Move
  dest : Row → Row
  mask : Nat
  sound : ∀ i, mask.testBit (dest i).val = true →
    run (join b (corner i)) word = join (run b word) (corner (dest i))
  finish : ∀ j : Row, mask.testBit j.val = true →
    within (join (run b word) (corner j)) (n - word.length)
  budget : word.length ≤ n

theorem expand {s b : State} {n : Nat} (hs : legal s) (hb : ∀ j, b j < 60)
    (done : ∀ i : Row, within (join b (corner i)) n)
    (a : Symmetry.Index) (matchBase : sameBase s (Symmetry.act a b)) : within s n := by
  apply Fibre.reduce table _ _ (Symmetry.generated hb a) matchBase hs
  · rintro _ rfl
    exact hb
  · rintro _ rfl _ ⟨i,rfl⟩
    exact done i

theorem cover {s b : State} {n : Nat} (hs : legal s) (hb : ∀ j, b j < 60)
    (routes : List (Route b n))
    (full : ∀ i : Row, ∃ r ∈ routes, r.mask.testBit (r.dest i).val = true)
    (a : Symmetry.Index) (matchBase : sameBase s (Symmetry.act a b)) : within s n := by
  refine expand hs hb (fun i => ?_) a matchBase
  obtain ⟨r,_,h⟩ := full i
  have endpt := r.finish _ h
  rw [← r.sound i h] at endpt
  exact prepend endpt (Nat.le_of_eq (Nat.add_sub_of_le r.budget))

/-- A packed input mask may omit hits. Every bit it includes must
route to a certified destination. -/
structure Packed (b : State) (n : Nat) extends Route b n where
  inputs : Nat
  valid : ∀ i : Row, inputs.testBit i.val = true → mask.testBit (dest i).val = true

def union {b n} (rs : List (Packed b n)) : Nat :=
  rs.foldr (fun r acc => r.inputs ||| acc) 0

set_option exponentiation.threshold 12000 in
theorem packedCover {s b : State} {n : Nat} (hs : legal s) (hb : ∀ j, b j < 60)
    (rs : List (Packed b n)) (full : union rs = 2^11520 - 1)
    (a : Symmetry.Index) (matchBase : sameBase s (Symmetry.act a b)) : within s n := by
  refine cover hs hb (rs.map Packed.toRoute) ?_ a matchBase
  intro i
  have h : (union rs).testBit i.val = true := by
    rw [full, Nat.testBit_two_pow_sub_one]
    exact decide_eq_true i.isLt
  clear full
  induction rs with
  | nil => simp [union] at h
  | cons r rs ih =>
    change (r.inputs ||| union rs).testBit i.val = true at h
    rw [Nat.testBit_or, Bool.or_eq_true] at h
    rcases h with hit | more
    · exact ⟨r.toRoute, List.mem_cons_self, r.valid i hit⟩
    · obtain ⟨q,hq,hbit⟩ := ih more
      exact ⟨q, List.mem_cons_of_mem _ hq, hbit⟩

theorem mixed32 {B} (census : Mixed.compare B)
    (check : ∀ b, B b → (∀ j, b j < 60) ∧ ∀ i : Row, transferred (join b (corner i)))
    {s} (hs : legal s) (h : ¬reachesIn false s 10) (g : ¬reachesIn true s 9) :
    within s 32 := by
  rcases census s hs h g with direct | ⟨b,hb,a,matchBase⟩
  · exact weaken (Replay.exceptions s direct) (by decide)
  exact expand hs (check b hb).1 (fun i => transfer32 ((check b hb).2 i)) a matchBase

end Fto.Spatial
