import Fto.NativeFinishes
import Fto.KeyList12

namespace Fto.Physical.KeyBatch.Sparse
open Sliced Algebra Coverage

set_option maxHeartbeats 300000000
set_option maxRecDepth 8192

def entries := pages.flatMap Page.entries

theorem entryCount : entries.length = 576206 := by
  rw [entries,List.length_flatMap]
  have h : ∀ p : Page, p.entries.length = p.count := by
    intro p
    simp [Page.entries]
  simp only [h]
  exact count

theorem noDuplicates : entries.Nodup := by
  apply distinct
  · decide +kernel
  · decide +kernel

theorem tailCount : entries.length * Shell.tails.length = 18438592 := by
  rw [entryCount,Shell.tail_size]

def listed (k : RingId) (b : Colours) :=
  ∃ p ∈ pages, ∃ i : Fin p.count, p.ring = k ∧ p.key i = b

/-- The reference state is a concrete packed lane *after* the initial
    shift. It is fixed by the certificate, independent of any choice
    of a witness for reachability. -/
def reference (p : Page) (i : Fin p.count) := lane p.batch.start i.val

theorem exceptions {p : Page} (hp : p ∈ pages) (i : Fin p.count) (w : Block)
    (bad : ¬ within (run (keyState p.ring (p.key i)) (turns w)) 22) :
    ∃ u ∈ Shell.tails,
      Multi.AtShift (reference p i) u (run (keyState p.ring (p.key i)) (turns w)) := by
  have ok : p.goodAt 12 = true := List.all_eq_true.mp checked p hp
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at ok
  have small : within (reference p i) 12 := weaken (replayBound p.batch ok.2 i) ok.1
  obtain ⟨a,ha⟩ := replayA i.isLt p.start p.pairs
  rw [p.beginAt] at ha
  have align : run (reference p i) (turns (back a ++ w)) =
      run (keyState p.ring (p.key i)) (turns w) := by
    change run (lane (p.pairs.foldl (advanceA p.count) p.start) i.val) _ = _
    rw [← ha,turns,turns,List.map_append,run_append,run_back]
    rfl
  have tail := (HA.sparseAnchor _ small (back a ++ w)).resolve_right
    (fun h => bad (align ▸ h))
  obtain ⟨u,hu,hc,he⟩ := tail
  exact ⟨u,hu,align ▸ Multi.realizes _ u (back a ++ w) hc he⟩

def Tails := ∀ p ∈ pages, ∀ i : Fin p.count, ∀ u ∈ Shell.tails,
  ∀ t, Multi.AtShift (reference p i) u t → within t 22

def Outside := ∀ k, Family.required .eleven k = true →
  ∀ b, balanced b → ¬ Listed k b → ¬ listed k b → ∀ a : Block,
    within (run (keyState k b) (turns a)) 22

theorem remaining (t : Tails) (o : Outside) : Remaining := by
  intro k hk b hb hn a
  by_cases h : listed k b
  · obtain ⟨p,hp,i,rfl,rfl⟩ := h
    apply Classical.byContradiction
    intro bad
    obtain ⟨u,hu,he⟩ := exceptions hp i a bad
    exact bad (t p hp i u hu _ he)
  exact o k hk b hb hn h a

theorem sparse32 (entrances : Family.Missing .eleven) (t : Tails) (o : Outside)
    (long : Family.Long .eleven) : upper 32 :=
  native32 entrances (remaining t o) long

end Fto.Physical.KeyBatch.Sparse
