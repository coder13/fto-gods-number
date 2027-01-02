import CostedPrefixBall
import ChargedSegments

/-! A mixed checkerboard seam with individually priced B endpoints.
    The short replacements are physically linked to the raw seams. -/
namespace Fto.Construct23.PricedSeamForest
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.BOrbitForest Fto.Construct23.ChargedSegments
open Fto.Construct23.ArrivalUnion Fto.Construct23.ElevenBlocks
set_option maxRecDepth 100000
set_option maxHeartbeats 0
noncomputable section
attribute [local irreducible] CostedPrefixBall.allKeys

abbrev Key := Shell.Index × Edge

structure Seam where
  head : List Move
  segments : List Segment
  keys : List Key

def original (s : Seam) : State := run solved (s.head ++ raw s.segments)
def expansion (s : Seam) : List Move := s.head ++ short s.segments
def panel (ss : List Seam) : List (List Move × List Key) :=
  ss.map fun s => (expansion s, s.keys)
def endpoints (ss : List Seam) : List State := pricedForest (panel ss)

/-- Replacement respects the complete physical state, not only the
    checkerboard coordinate or a selected projection. -/
theorem expansion_eq (s : Seam) : run solved (expansion s) = original s := by
  have hb : bounded solved := by unfold bounded; decide +kernel
  unfold expansion original
  rw [run_append, run_append, replace_all _ _ (bounded_run _ hb _)]

/-- Each endpoint pays for the actual short seam and its own B word.
    Distinct B-invariant signatures of the raw endpoints establish
    disjointness of all the supplied groups. -/
theorem certified {κ : Type} (key : State → κ)
    (inv : ∀ {s t}, Reaches s t → key s = key t)
    (ss : List Seam) (k : Nat)
    (sep : (ss.map (fun s => key (original s))).Nodup)
    (nd : ∀ s ∈ ss, s.keys.Nodup)
    (budget : ∀ s ∈ ss, ∀ z ∈ s.keys, ∃ d, shortKey d z ∧
      d + (s.head.length + cost s.segments) ≤ k) :
    (endpoints ss).Nodup ∧
      (endpoints ss).length = (ss.map (fun s => s.keys.length)).sum ∧
      ∀ t ∈ endpoints ss, legal t ∧ within t k := by
  have hsep : ((panel ss).map (fun p => key (run solved p.1))).Nodup := by
    have he : (ss.map (fun s => key (run solved (expansion s)))) =
        ss.map (fun s => key (original s)) :=
      List.map_congr_left (fun s _ => congrArg key (expansion_eq s))
    simpa only [panel, List.map_map, Function.comp_def, he] using sep
  have hk : ∀ p ∈ panel ss, p.2.Nodup := by
    intro p hp
    obtain ⟨s,hs,rfl⟩ := List.mem_map.mp hp
    exact nd s hs
  have hc : ∀ p ∈ panel ss, ∀ z ∈ p.2,
      ∃ d, shortKey d z ∧ d + p.1.length ≤ k := by
    intro p hp z hz
    obtain ⟨s,hs,rfl⟩ := List.mem_map.mp hp
    obtain ⟨d,hd,hc⟩ := budget s hs z hz
    refine ⟨d,hd,?_⟩
    have hlen := short_length s.segments
    simp only [expansion, List.length_append]
    omega
  obtain ⟨hn,hl,hh⟩ := priced_forest_spec key k inv (panel ss) hsep hk hc
  refine ⟨hn,?_,hh⟩
  simpa only [endpoints, panel, List.map_map, Function.comp_def] using hl

/-- A raw seam plus a certified short B key has the same endpoint as
    the expanded physical route. This is a membership equivalence for
    the supplied catalogue, with no claim of catalogue completeness. -/
theorem mem_iff (ss : List Seam) (t : State) :
    t ∈ endpoints ss ↔ ∃ s ∈ ss, ∃ z ∈ s.keys,
      atKey (original s) z = t := by
  constructor
  · intro h
    obtain ⟨p,hp,ht⟩ := List.mem_flatMap.mp h
    obtain ⟨s,hs,rfl⟩ := List.mem_map.mp hp
    obtain ⟨z,hz,he⟩ := List.mem_map.mp ht
    refine ⟨s,hs,z,hz,?_⟩
    rw [← expansion_eq]
    exact he
  · rintro ⟨s,hs,z,hz,he⟩
    apply List.mem_flatMap.mpr
    refine ⟨(expansion s,s.keys),List.mem_map.mpr ⟨s,hs,rfl⟩,?_⟩
    apply List.mem_map.mpr
    refine ⟨z,hz,?_⟩
    rw [expansion_eq]
    exact he

/-- A full B tail has a certified eleven-turn word for every key.
    This uses the kernel-checked checkerboard diameter. -/
theorem full_tail (z : Key) : shortKey 11 z :=
  ⟨FullBPhysical.wordAt z.1 z.2, (FullBPhysical.wordAt_spec _ _).1,
    (FullBPhysical.wordAt_spec _ _).2⟩

/-- A mixed A/B seam followed by the complete B inventory. -/
def fullTail (head : List Move) (ts : List Segment) : Seam :=
  ⟨head,ts,CostedPrefixBall.allKeys⟩

/-- A panel of variable-priced physical seams. Each seam is charged
    independently before the complete B tail. The caller supplies a
    separator for the raw endpoints, so overlapping orbits cannot be
    counted twice. -/
theorem full_tail_panel {κ : Type} (key : State → κ)
    (inv : ∀ {s t}, Reaches s t → key s = key t)
    (n : Nat) (args : List (List Move × List Segment))
    (sep : ((args.map (fun a => key (original (fullTail a.1 a.2))))).Nodup)
    (budget : ∀ a ∈ args, a.1.length + cost a.2 + 11 ≤ n) :
    let ss := args.map (fun a => fullTail a.1 a.2)
    (endpoints ss).Nodup ∧ (endpoints ss).length = args.length * 933120 ∧
      ∀ t ∈ endpoints ss, legal t ∧ within t n := by
  dsimp only
  have hs : ((args.map (fun a => fullTail a.1 a.2)).map
      (fun s => key (original s))).Nodup := by
    simpa only [List.map_map, Function.comp_def] using sep
  have hn : ∀ s ∈ args.map (fun a => fullTail a.1 a.2), s.keys.Nodup := by
    intro s h
    obtain ⟨a,_,rfl⟩ := List.mem_map.mp h
    change CostedPrefixBall.allKeys.Nodup
    exact CostedPrefixBall.allKeys_nodup
  have hc : ∀ s ∈ args.map (fun a => fullTail a.1 a.2), ∀ z ∈ s.keys,
      ∃ d, shortKey d z ∧ d + (s.head.length + cost s.segments) ≤ n := by
    intro s h z hz
    obtain ⟨a,ha,rfl⟩ := List.mem_map.mp h
    exact ⟨11,full_tail z,by
      change 11 + (a.1.length + cost a.2) ≤ n
      have := budget a ha
      omega⟩
  obtain ⟨hd,hl,hw⟩ := certified key inv _ n hs hn hc
  refine ⟨hd,?_,hw⟩
  rw [hl]
  simp only [List.map_map, Function.comp_def, fullTail,
    CostedPrefixBall.allKeys, List.length_map, List.length_finRange]
  clear sep budget hs hn hc hd hl hw
  induction args with
  | nil => rfl
  | cons a args ih =>
    simp only [List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul]
    rw [ih]
    omega

/-- Transfer the certified catalogue to a target after a charged access
    word and a paired symmetry. The full physical endpoint must match. -/
theorem after_access {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (ss : List Seam) (k n : Nat)
    (cover : ∀ t ∈ endpoints ss, legal t ∧ within t k)
    (hit : Symmetry.act a (run s w) ∈ endpoints ss)
    (budget : w.length + k ≤ n) : within s n := by
  have h := (cover _ hit).2
  have h' := (Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a k).2 h
  exact prepend h' budget

/-- A global theorem needs physical supply of an affordable access for
    every legal state. The seam count alone does not imply this. -/
theorem upper_of_access {κ : Type} (key : State → κ)
    (inv : ∀ {s t}, Reaches s t → key s = key t)
    (ss : List Seam) (k n : Nat)
    (sep : (ss.map (fun s => key (original s))).Nodup)
    (nd : ∀ s ∈ ss, s.keys.Nodup)
    (budget : ∀ s ∈ ss, ∀ z ∈ s.keys, ∃ d, shortKey d z ∧
      d + (s.head.length + cost s.segments) ≤ k)
    (supply : ∀ s, legal s → ∃ w : List Move, ∃ a : Symmetry.Index,
      Symmetry.act a (run s w) ∈ endpoints ss ∧ w.length + k ≤ n) :
    upper n := by
  have h := (certified key inv ss k sep nd budget).2.2
  intro s hs
  obtain ⟨w,a,hw,hc⟩ := supply s hs
  exact after_access hs w a ss k n h hw hc

#print axioms upper_of_access
#print axioms after_access
#print axioms full_tail_panel
#print axioms expansion_eq
#print axioms certified
#print axioms mem_iff
end
end Fto.Construct23.PricedSeamForest
