import Fto.TwoAnchor
import Fto.LongFamily
import Fto.PairNine

namespace Fto.Physical.KeyBatch.Mixed
open Algebra Sliced Coverage TwoAnchor

private theorem anchored14 (p : Page) (h : p.goodAt 14 = true) (i : Fin p.count) :
    within (run (keyState p.ring (p.key i)) (turns (word i.val p.pairs))) 14 := by
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at h
  rw [← p.beginAt,replay i.isLt]
  exact weaken (replayBound p.batch h.2 i) h.1

private theorem cover (s : State) (u v w : List Shift)
    (hu : within (run s (u.map move)) 13)
    (hv : within (run s (v.map move)) 14)
    (safe : ∀ p ∈ Thin9.tails,
      let d := cWord (back v ++ u)
      d ≠ Shell.perm p.1 ∧ d ∘ Algebra.flip ≠ Shell.perm p.1) :
    within (run s (w.map move)) 23 := by
  by_cases hw : paired w u
  · let a := back v ++ w
    obtain ⟨c,hc⟩ := Shell.represented HA.valid a
    have h := Thin9.cert.2 c.val (Nat.zero_le _) c.isLt (eWord a)
    rw [show Fin.ofNat 11520 c.val = c from Fin.ext (Nat.mod_eq_of_lt c.isLt)] at h
    rcases h with hit | miss
    · have done := Shell.via _ hv a (Shell.witness HA.valid 9 (by decide) c _
        hit |>.elim fun b hb => ⟨b,hb.1,hb.2.1.trans hc,hb.2.2⟩)
      simpa only [a,List.map_append,run_append,run_back] using done
    · obtain ⟨h₁,h₂⟩ := safe _ miss
      exfalso
      unfold a at hc
      rw [c_append] at hc
      rcases hw with e|e
      · apply h₁
        rw [c_append,← e,hc]
      · apply h₂
        rw [c_append, hc]
        funext j
        simp only [Function.comp_apply,e,c_flip]
  · obtain ⟨path,hlen,he⟩ := short_route HA.short s u w
      (fun h => hw (joined (Or.inl rfl) h))
    rw [← he] at hu
    exact prepend hu (by omega)

theorem solve (t : Duo) (h : t.main.goodAt 13 = true) (ha : t.alt.goodAt 14 = true)
    (i : Fin t.main.count)
    (safe : ∀ u ∈ Thin9.tails,
      let d := cWord (back (word i.val t.pairs) ++ word i.val t.main.pairs)
      d ≠ Shell.perm u.1 ∧ d ∘ Algebra.flip ≠ Shell.perm u.1) :
    LongFamily.solves23 (t.main.entry i.val) := by
  intro w
  exact cover _ _ _ w (TwoAnchor.anchored t.main h i) (anchored14 t.alt ha i) safe

end Fto.Physical.KeyBatch.Mixed
