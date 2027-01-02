import Fto.Lower.Batch
import Fto.Symmetry

/-!
A single path factor from solved can be used with every matching setup.
The choice of symmetry may depend on the setup. The solved side is a set
of actual positions, so repeated paths to the same position need no extra
coverage checks. This does not deduplicate inverse endpoints.
-/
namespace Fto.Lower.FamilyWaveFree

structure Left where
  turns : List Move
  symm : Symmetry.Index
  bound : turns.length ≤ 10

structure Right where
  turns : List Move
  frame : Fin 12
  bound : turns.length ≤ 13

def finish (r : Right) := run (Orbit.frame r.frame) r.turns
def recover (p : Left) (y : State) := run (Symmetry.act p.symm y) (undo p.turns)

private theorem rangeRun (s : State) (w : List Move) (h : ∀ i, s i < 60) :
    ∀ i, run s w i < 60 := by
  induction w generalizing s with
  | nil => exact h
  | cons m w ih => exact ih (step s m) (fun i => h (src m i))

private theorem labels (r : Right) : ∀ i, finish r i < 60 := by
  have h : ∀ i, solved i < 60 := by decide +kernel
  exact rangeRun _ _ (fun i => h _)

theorem factor (r : Right) : within (finish r) 13 := by
  refine ⟨undo r.turns, by rw [undo_length]; exact r.bound, r.frame, ?_⟩
  exact run_undo _ _

/-- This applies to all pairs, without a new path-length check for each pair. -/
theorem product (p : Left) (r : Right) : within (recover p (finish r)) 23 := by
  have h := Symmetry.expand (labels r) (factor r) p.symm
  have e : run (recover p (finish r)) p.turns = Symmetry.act p.symm (finish r) :=
    (run_eq _ _ _).mpr rfl
  exact prepend (u := p.turns) (e.symm ▸ h : within (run (recover p (finish r)) p.turns) 13)
    (Nat.add_le_add_right p.bound 13)

/-- The lookup is exact on starting bodies and on original corner rows. -/
theorem match_iff (x : State) (p : Left) (y : State) :
    x = recover p y ↔
      run (body x) p.turns = body (Symmetry.act p.symm y) ∧
      run (corners x) p.turns = corners (Symmetry.act p.symm y) := by
  unfold recover
  rw [← run_eq, ← body_run, ← corners_run]
  exact ⟨fun e => ⟨congrArg body e, congrArg corners e⟩, fun h => parts h.1 h.2⟩

def supplied (ps : List Left) (rs : List Right) (x : State) :=
  ∃ p ∈ ps, ∃ r ∈ rs, x = recover p (finish r)

theorem sound {ps : List Left} {rs : List Right} {x : State}
    (h : supplied ps rs x) : within x 23 := by
  obtain ⟨p, _, r, _, rfl⟩ := h
  exact product p r

theorem compress (ps : List Left) (rs : List Right) (x : State) (ys : List State)
    (index : ∀ y, y ∈ ys ↔ y ∈ rs.map finish) :
    supplied ps rs x ↔ ∃ p ∈ ps, ∃ y ∈ ys, x = recover p y := by
  simp only [index, List.mem_map]
  constructor
  · rintro ⟨p, hp, r, hr, e⟩
    exact ⟨p, hp, finish r, ⟨r, hr, rfl⟩, e⟩
  · rintro ⟨p, hp, _, ⟨r, hr, rfl⟩, e⟩
    exact ⟨p, hp, r, hr, e⟩

/-! A corner test on a union of meeting groups. The test excludes whole
families only from this particular collection of paths. -/

abbrev Group := List Left × List Right

def hasPath (groups : List Group) (x : State) :=
  ∃ g ∈ groups, supplied g.1 g.2 x

noncomputable def needed (p : Left) (k : State) (r : Right) : Bool := by
  classical
  exact decide (run k p.turns = corners (Symmetry.act p.symm (finish r)))

noncomputable def probe (groups : List Group) (k : State) : List State :=
  groups.flatMap fun g => g.1.flatMap fun p =>
    (g.2.filter (needed p k)).map fun r => body (recover p (finish r))

private theorem needed_iff (p : Left) (k : State) (r : Right) :
    needed p k r = true ↔ k = corners (recover p (finish r)) := by
  classical
  unfold needed recover
  rw [decide_eq_true_iff, run_eq, corners_run]

theorem probe_iff (groups : List Group) (x : State) :
    body x ∈ probe groups (corners x) ↔ hasPath groups x := by
  simp only [probe, List.mem_flatMap, List.mem_map, List.mem_filter, needed_iff]
  constructor
  · rintro ⟨g, hg, p, hp, r, ⟨hr, hc⟩, hb⟩
    exact ⟨g, hg, p, hp, r, hr, parts hb.symm hc⟩
  · rintro ⟨g, hg, p, hp, r, hr, rfl⟩
    exact ⟨g, hg, p, hp, r, ⟨hr, rfl⟩, rfl⟩

theorem hit (groups : List Group) (x : State)
    (h : body x ∈ probe groups (corners x)) : within x 23 := by
  obtain ⟨_, _, hs⟩ := (probe_iff groups x).mp h
  exact sound hs

/-- Different corners may be served by different meeting groups. -/
theorem necessary (groups : List Group) (xs : List State) (b : State)
    (fixed : ∀ x ∈ xs, body x = b)
    (complete : ∀ x ∈ xs, hasPath groups x) :
    ∀ k ∈ xs.map corners, b ∈ probe groups k := by
  intro k hk
  obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hk
  rw [← fixed x hx]
  exact (probe_iff groups x).mpr (complete x hx)

/-- A probe with few pairs places a ceiling on the number of distinct
bodies a particular route collection could complete, even under overlap. -/
theorem probe_ceiling (groups : List Group) (bodies : List State) (k : State)
    (unique : bodies.Nodup)
    (h : ∀ b ∈ bodies, ∃ x, body x = b ∧ corners x = k ∧ hasPath groups x) :
    bodies.length ≤ (probe groups k).length := by
  apply unique.length_le_of_subset
  intro b hb
  obtain ⟨x, rfl, rfl, hx⟩ := h b hb
  exact (probe_iff groups x).mpr hx

/-- How many additional pairs must a new batch supply at this corner?
Only distinct hits count towards the old coverage. The new batch may
overlap and may contain repetitions. -/
theorem supplement (old extra : List Group) (bodies hits : List State) (k : State)
    (unique : bodies.Nodup)
    (oldBound : ∀ b ∈ bodies, b ∈ probe old k → b ∈ hits)
    (complete : ∀ b ∈ bodies, ∃ x, body x = b ∧ corners x = k ∧ hasPath (old ++ extra) x) :
    bodies.length - hits.length ≤ (probe extra k).length := by
  have sub : bodies ⊆ hits ++ probe extra k := by
    intro b hb
    obtain ⟨x, rfl, rfl, hx⟩ := complete b hb
    have h := (probe_iff (old ++ extra) x).mpr hx
    rw [probe, List.flatMap_append, List.mem_append] at h
    exact List.mem_append.mpr (h.imp_left (oldBound _ hb))
  have count := unique.length_le_of_subset sub
  rw [List.length_append] at count
  omega

end Fto.Lower.FamilyWaveFree
