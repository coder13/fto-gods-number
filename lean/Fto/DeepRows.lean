import Fto.ClippedRanks

namespace Fto.Physical.ProductGraph.BitDownhill
open Projection RankPlanes SingleSide

/-- A mask supplied by the single-side proof. The rare-slot join is the
only other way to remove a high lane from this obligation. -/
def covered (p : Plane) (c : C) (done : Nat) : Bool :=
  let need := high p &&& (2^Width - 1)
  (need &&& (done ||| seeds c rareSlots)) == need

theorem contains {p : Plane} {c : C} {done : Nat} (ok : covered p c done = true)
    (q : Slot) (hc : row q = c) (h : 10 ≤ p.read (col q).val)
    (regular : q ∉ rareSlots) : done.testBit (col q).val = true := by
  subst c
  have hi := (high_iff p _).mpr h
  have keep := congrArg (fun n : Nat => n.testBit (col q).val) (beq_iff_eq.mp ok)
  simp only [Nat.testBit_and,Nat.testBit_or,hi,Nat.testBit_two_pow_sub_one,
    decide_eq_true (col q).isLt,Bool.true_and,Bool.and_true,Bool.or_eq_true] at keep
  exact keep.resolve_right (fun hs => regular (seed q _ hs))

def SoundMask (p : Table) (done : C → Nat) : Prop :=
  ∀ q : Slot, (done (row q)).testBit (col q).val = true →
    Fibre32 ((concrete (clipped p)).rep q)

theorem deep {p : Table} {done : C → Nat} (valid : SoundMask p done)
    (cover : ∀ c, covered (p c) c (done c) = true) :
    ∀ q, 10 ≤ rank p q → q ∉ rareSlots → Fibre32 ((concrete (clipped p)).rep q) :=
  fun q hi ordinary => valid q (contains (cover _) q rfl hi ordinary)

theorem mask32 {p : Table} (l : large p) {w : C → Move → Network}
    (v : ∀ c m, Verified c m (w c m))
    (ok : ∀ c, scan p w c = true)
    (base : ∀ j, j ≠ 0 → ∀ b s, legal s → canon (b,s) = target j → within s 23)
    {done : C → Nat} (valid : SoundMask p done)
    (cover : ∀ c, covered (p c) c (done c) = true) : upper 32 :=
  finish l v ok base (deep valid cover)

end Fto.Physical.ProductGraph.BitDownhill
