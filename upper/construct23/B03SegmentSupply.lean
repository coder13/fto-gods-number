import B03SupplyOutside

/-! Costed, side-changing schedules for the supplied B03 target family.
    Runs are maximal in the displayed words, not necessarily shortest. -/
namespace Fto.Construct23.B03SegmentSupply
open Fto Fto.Construct23.B03TargetSupply Fto.Construct23.B03SupplyOutside
open Fto.Construct23.B03Predecessors
set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

def board (m : Move) : Bool := m.val % 8 == 3 || m.val % 8 == 4 ||
  m.val % 8 == 6 || m.val % 8 == 7

abbrev Segment := Bool × List Move
def flatten (p : List Segment) : List Move := p.flatMap Prod.snd
def proper : List Segment → Prop
  | [] => True
  | x :: xs => x.2 ≠ [] ∧ (∀ m ∈ x.2, board m = x.1) ∧
      (xs.head?.map Prod.fst ≠ some x.1) ∧ proper xs

def mapSeg (f : Bool → Bool) (g : Move → Move) (x : Segment) : Segment :=
  (f x.1, x.2.map g)

private theorem proper_map (f : Bool → Bool) (g : Move → Move)
    (inj : Function.Injective f) (hf : ∀ m, board (g m) = f (board m))
    (p : List Segment) (hp : proper p) :
    proper (p.map (mapSeg f g)) := by
  induction p with
  | nil => exact True.intro
  | cons x xs ih =>
    obtain ⟨hn, hb, hc, ht⟩ := hp
    refine ⟨?_, ?_, ?_, ih ht⟩
    · exact fun h => hn (List.map_eq_nil_iff.mp h)
    · intro m hm
      obtain ⟨n, hn, rfl⟩ := List.mem_map.mp hm
      change board (g n) = f x.1
      rw [hf, hb n hn]
    · cases xs with
      | nil => simp
      | cons y ys =>
        change some (f y.1) ≠ some (f x.1)
        intro he
        apply hc
        exact congrArg some (inj (Option.some.inj he))

private def properDec : (p : List Segment) → Decidable (proper p)
  | [] => isTrue True.intro
  | x :: xs =>
    letI := properDec xs
    inferInstanceAs (Decidable (x.2 ≠ [] ∧
      (∀ m ∈ x.2, board m = x.1) ∧
      (xs.head?.map Prod.fst ≠ some x.1) ∧ proper xs))


private theorem flatten_map (f : Bool → Bool) (g : Move → Move)
    (p : List Segment) :
    flatten (p.map (mapSeg f g)) = (flatten p).map g := by
  simp only [flatten, List.flatMap_map, List.map_flatMap]
  rfl

private theorem board_generator : ∀ k : Orbit.Generator,
    (∀ m, board (Orbit.mv k m) = board m) ∨
      (∀ m, board (Orbit.mv k m) = !(board m)) := by
  decide +kernel

/-- Transport a charged schedule along a physical symmetry path.
    Both segment count and total actual move count are retained. -/
theorem schedule_transport {s t : State} (h : Orbit.From (· = s) t)
    (p : List Segment) (hp : proper p) (hg : goal (run s (flatten p))) :
    ∃ q : List Segment, proper q ∧ q.length = p.length ∧
      (flatten q).length = (flatten p).length ∧ goal (run t (flatten q)) := by
  induction h with
  | start he =>
    subst_vars
    exact ⟨p, hp, rfl, rfl, hg⟩
  | @change t k _ ih =>
    obtain ⟨q, hq, hl, hw, hg⟩ := ih
    have transport (f : Bool → Bool) (inj : Function.Injective f)
        (hf : ∀ m, board (Orbit.mv k m) = f (board m)) :
        ∃ r : List Segment, proper r ∧ r.length = p.length ∧
          (flatten r).length = (flatten p).length ∧
          goal (run (Orbit.act k t) (flatten r)) := by
      refine ⟨q.map (mapSeg f (Orbit.mv k)), proper_map _ _ inj hf _ hq,
        by simpa using hl, ?_, ?_⟩
      · rw [flatten_map, List.length_map, hw]
      · rw [flatten_map, ← Orbit.equiv]
        obtain ⟨r, hr⟩ := hg
        rw [hr]
        exact ⟨Orbit.rot k r, funext (Orbit.correct k r)⟩
    rcases board_generator k with hk | hk
    · exact transport id (fun _ _ h => h) hk
    · exact transport Bool.not (fun _ _ h => Bool.not_inj h) hk

def baseSchedule (j : Fin 5) : List Segment :=
  (#[[(true,[7,6,3,15]),(false,[1]),(true,[15]),(false,[5]),(true,[11]),(false,[1,10,0,13]),(true,[11]),(false,[9]),(true,[3,4]),(false,[9,2,9]),(true,[6]),(false,[0])],
    [(false,[10,1]),(true,[3]),(false,[8]),(true,[12]),(false,[1]),(true,[14,7]),(false,[0]),(true,[3,12]),(false,[8]),(true,[14,3,14]),(false,[13,0]),(true,[11,6,11,15])],
    [(true,[6]),(false,[5]),(true,[6]),(false,[8]),(true,[11]),(false,[5]),(true,[12,7]),(false,[0]),(true,[6,11]),(false,[8]),(true,[12,6,12]),(false,[10,0]),(true,[14,4,14,15])],
    [(false,[5,9]),(true,[11,14,7]),(false,[9]),(true,[14]),(false,[8]),(true,[11,15,12,11]),(false,[2]),(true,[15]),(false,[5,2]),(true,[4]),(false,[5]),(true,[7,12,3])],
    [(false,[13,9]),(true,[11,15]),(false,[13]),(true,[6,12]),(false,[10,1]),(true,[15,14]),(false,[5]),(true,[14,4,7]),(false,[0,1,13,10]),(true,[4]),(false,[5])]] : Array (List Segment)).getD j.val []

private theorem base_proper (j : Fin 5) : proper (baseSchedule j) :=
  @of_decide_eq_true _ (properDec _) ((by decide +kernel :
    ∀ j : Fin 5, @decide _ (properDec (baseSchedule j)) = true) j)

theorem base_schedule (j : Fin 5) :
    proper (baseSchedule j) ∧ flatten (baseSchedule j) = baseWord j ∧
      (flatten (baseSchedule j)).length = 21 ∧
      11 ≤ (baseSchedule j).length ∧ (baseSchedule j).length ≤ 13 := by
  exact ⟨base_proper j,
    (by decide +kernel : ∀ j : Fin 5, flatten (baseSchedule j) = baseWord j) j,
    (by decide +kernel : ∀ j : Fin 5, (flatten (baseSchedule j)).length = 21) j,
    (by decide +kernel : ∀ j : Fin 5, 11 ≤ (baseSchedule j).length) j,
    (by decide +kernel : ∀ j : Fin 5, (baseSchedule j).length ≤ 13) j⟩

theorem base_goal (j : Fin 5) :
    goal (run (baseState j) (flatten (baseSchedule j))) := by
  rw [(base_schedule j).2.1]
  exact ⟨baseFrame j, base_replay j⟩

/-- The chosen physical target has a replayable, explicitly priced
    side-changing schedule. The run count describes this certificate. -/
theorem target_schedule (j : Fin 80) :
    ∃ q : List Segment, proper q ∧ 11 ≤ q.length ∧ q.length ≤ 13 ∧
      (flatten q).length = 21 ∧
      goal (run (chosenTarget j) (flatten q)) := by
  let r := receipt j
  let b := r.base
  have h₁ := Symmetry.generated (Symmetry.legal_labels (base_bound b).1) r.sym
  have h₂ := Symmetry.generated
    (Symmetry.legal_labels (legal_run root_legal (receipt j).headWord)) r.selectSym
  rw [receipt_replay] at h₂
  have h₃ := Symmetry.generated
    (Symmetry.legal_labels (SymmetryLegalTransfer.paired_transfer
      (base_bound b).1 r.sym 21).1) r.selectSym
  -- The selected target is the composition of the two physical actions.
  change Orbit.From (· = Symmetry.act r.sym (baseState b))
    (Symmetry.act r.selectSym (Symmetry.act r.sym (baseState b))) at h₃
  obtain ⟨q, hq, hl, hw, hg⟩ :=
    schedule_transport h₁ (baseSchedule b) (base_schedule b).1 (base_goal b)
  obtain ⟨u, hu, hul, huw, hug⟩ := schedule_transport h₃ q hq hg
  refine ⟨u, hu, ?_, ?_, ?_, ?_⟩
  · rw [hul, hl]; exact (base_schedule b).2.2.2.1
  · rw [hul, hl]; exact (base_schedule b).2.2.2.2
  · rw [huw, hw]; exact (base_schedule b).2.2.1
  · change goal (run (Symmetry.act r.selectSym (run root r.headWord)) (flatten u))
    rw [receipt_replay]
    exact hug

#print axioms target_schedule
end Fto.Construct23.B03SegmentSupply
