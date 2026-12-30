import Fto.Scatter
import Fto.TailGroup

namespace Fto.Physical.KeyBatch
open Algebra Sliced Coverage

structure TailBundle where
  source : Scatter
  groups : List TailGroup

namespace TailBundle

def stage (b : TailBundle) := b.source.parent

def Ready (b : TailBundle) : Prop :=
  b.source.ok = true ∧
  b.groups.all TailGroup.ok = true ∧
  b.groups.map TailGroup.main = List.replicate b.groups.length b.source.sub ∧
  b.groups.flatMap TailGroup.offsets = Shell.tails ∧
  (b.groups.all fun g => g.marked == ones g.count) = true

/-- The dense subpage may use a different reference anchor. Every one
of its 32 exceptional offsets must therefore be checked against that anchor. -/
theorem allSub {b : TailBundle} (h : b.Ready) (i : Fin b.source.sub.count) (a : Block) :
    within (run (keyState b.source.sub.ring (b.source.sub.key i)) (turns a)) 22 := by
  obtain ⟨ok,checked,main,offsets,full⟩ := h
  have hp := Scatter.primary ok
  let p := b.source.sub
  have small : within (lane p.batch.start i.val) 12 := by
    simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at hp
    exact weaken (replayBound p.batch hp.2 i) hp.1
  obtain ⟨v,hv⟩ := replayA i.isLt p.start p.pairs
  rw [p.beginAt] at hv
  have align : run (lane p.batch.start i.val) (turns (back v ++ a)) =
      run (keyState p.ring (p.key i)) (turns a) := by
    change run (lane (p.pairs.foldl (advanceA p.count) p.start) i.val) _ = _
    rw [← hv,turns,turns,List.map_append,run_append,run_back]
    rfl
  have ans := HA.sparseAnchor _ small (back v ++ a)
  rw [show (back v ++ a).map move = turns (back v ++ a) from rfl,align] at ans
  rcases ans with ⟨u,hu,hc,he⟩ | done
  · rw [← offsets] at hu
    obtain ⟨g,hg,hu⟩ := List.mem_flatMap.mp hu
    have same : g.main = p := by
      have hm : g.main ∈ b.groups.map TailGroup.main := List.mem_map_of_mem hg
      rw [main] at hm
      exact (List.mem_replicate.mp hm).2
    obtain ⟨j,rfl⟩ := List.mem_iff_get.mp hu
    have valid := List.all_eq_true.mp checked g hg
    have covers : g.marked = ones g.count := beq_iff_eq.mp (List.all_eq_true.mp full g hg)
    have byShift := Multi.realizes (lane p.batch.start i.val) (g.offsets.get j) (back v ++ a) hc he
    rw [align] at byShift
    let k : Fin g.main.count := ⟨i.val,by rw [same]; exact i.isLt⟩
    refine g.solve valid k j ?_ _ ?_
    · have lt : g.main.count * j.val + k.val < g.count :=
        Nat.lt_of_lt_of_le (by rw [Nat.mul_succ]; exact Nat.add_lt_add_left k.isLt _)
          (Nat.mul_le_mul_left g.main.count j.isLt)
      rw [covers]
      have one := byte_repeat lt (by decide : 1 < 256)
      rw [Nat.mul_one] at one
      exact one ▸ (by decide : (1 : Nat) ≠ 0)
    · change Multi.AtShift (lane g.main.batch.start i.val) _ _
      rw [same]
      exact byShift
  · exact done

theorem covers {b : TailBundle} (h : b.Ready) (i : Fin b.stage.main.count)
    (m : byte b.stage.marked i.val = 0) (a : Block) :
    within (run (keyState b.stage.main.ring (b.stage.main.key i)) (turns a)) 22 := by
  obtain ⟨j,hk,hb⟩ := Scatter.hit h.1 i m
  unfold stage
  rw [hk,hb]
  exact allSub h j a

end TailBundle
end Fto.Physical.KeyBatch
