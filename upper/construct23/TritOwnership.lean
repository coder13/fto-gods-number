import Fto.Symmetry
import Fto.Projection

/-! Lift owned common-edge slices through the 81 opposite-board trits. -/
namespace Fto.Construct23.TritOwnership
open Fto

def digit (t : Fin 81) (f : Fin 4) : Fin 3 := Fin.ofNat 3 (t.val / 3^f.val)

def word (t : Fin 81) : List Move :=
  (List.finRange 4).flatMap fun f =>
    if digit t f = 0 then [] else if digit t f = 1 then [Projection.faceMove true f]
    else [inverse (Projection.faceMove true f)]

theorem word_length (t : Fin 81) : (word t).length ≤ 4 := by
  have h : ∀ t : Fin 81, (word t).length ≤ 4 := by decide +kernel
  exact h t

private theorem piece_edge (f : Fin 4) (i : Fin 3) : Projection.edge (Projection.piece true f i) :=
  (Projection.cycles true f i).1

-- Small native action table. A trit is distinguished by its action on
-- the first edge of each of the four independent face triples.
private theorem trit_action : ∀ (t : Fin 81) (f : Fin 4),
    run (fun i => i.val) (word t) (Projection.piece true f 0) =
      (Projection.piece true f (digit t f)).val := by decide +kernel

private theorem digit_ext : ∀ t u : Fin 81, (∀ f, digit t f = digit u f) → t = u := by
  decide +kernel

private theorem run_site (s : State) (w : List Move) (i : Site) :
    run s w i = s (Fin.ofNat 60 (run (fun j => j.val) w i)) := by
  induction w generalizing s with
  | nil => simp [run]
  | cons m w ih =>
    change run (step s m) w i = _
    rw [ih]
    have e := ih (step (fun j => j.val) m)
    change run (fun j => j.val) (m :: w) i = _ at e
    rw [e]
    change s (src m _) = s (Fin.ofNat 60 (src m _).val)
    congr 1
    apply Fin.ext
    exact (Nat.mod_eq_of_lt (src m _).isLt).symm

theorem separate (s t : State) (b : State)
    (hs : ∀ i, Projection.edge i → s i = b i)
    (ht : ∀ i, Projection.edge i → t i = b i)
    (inj : ∀ i j, Projection.edge i → Projection.edge j → b i = b j → i = j)
    {u v : Fin 81} (eq : run s (word u) = run t (word v)) : u = v := by
  apply digit_ext
  intro f
  have e := congrFun eq (Projection.piece true f 0)
  rw [run_site s, run_site t, trit_action, trit_action] at e
  have small (i : Site) : Fin.ofNat 60 i.val = i := Fin.ext (Nat.mod_eq_of_lt i.isLt)
  simp only [small] at e
  have e' := (hs _ (piece_edge f (digit u f))).symm.trans
    (e.trans (ht _ (piece_edge f (digit v f))))
  exact (Projection.distinct true f _ f _ (inj _ _ (piece_edge _ _) (piece_edge _ _) e')).2

private def back : List Move → List Move
  | [] => []
  | m :: w => back w ++ [inverse m]

private theorem undo (s : State) (w : List Move) : run (run s w) (back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (run (step s m) w) (back w ++ [inverse m]) = s
    rw [run_append, ih]
    exact undo_step s m

theorem run_injective (w : List Move) : Function.Injective (fun s : State => run s w) := by
  intro s t h
  simpa only [undo] using congrArg (fun x => run x (back w)) h

theorem within_run {s : State} {n : Nat} (h : within s n) (w : List Move) :
    within (run s w) (n + w.length) := by
  have one : ∀ (s : State) (n : Nat) (m : Move), within s n → within (step s m) (n+1) := by
    intro s n m h
    obtain ⟨v, hv, hg⟩ := h
    refine ⟨inverse m :: v, ?_, ?_⟩
    · simp only [List.length_cons]; omega
    · change goal (run (step (step s m) (inverse m)) v)
      rw [undo_step]
      exact hg
  induction w generalizing s n with
  | nil => exact h
  | cons m w ih =>
    change within (run (step s m) w) (n + (w.length+1))
    have hw := ih (one s n m h)
    simpa only [Nat.add_assoc, Nat.add_comm, Nat.add_left_comm] using hw

private theorem map_nd {α β : Type} (f : α → β) (xs : List α) (nd : xs.Nodup)
    (inj : Function.Injective f) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hn, hd⟩ := List.nodup_cons.mp nd
    apply List.nodup_cons.mpr
    constructor
    · intro h
      obtain ⟨y, hy, he⟩ := List.mem_map.mp h
      exact hn (inj he ▸ hy)
    · exact ih hd

private theorem flat_nd {α β : Type} (xs : List α) (f : α → List β)
    (each : ∀ i ∈ xs, (f i).Nodup)
    (apart : ∀ i ∈ xs, ∀ j ∈ xs, i ≠ j → ∀ x ∈ f i, ∀ y ∈ f j, x ≠ y)
    (nd : xs.Nodup) : (xs.flatMap f).Nodup := by
  induction xs with
  | nil => simp
  | cons i xs ih =>
    obtain ⟨hi, hn⟩ := List.nodup_cons.mp nd
    rw [List.flatMap_cons, List.nodup_append]
    refine ⟨each i (by simp), ?_, ?_⟩
    · apply ih
      · intro j hj; exact each j (by simp [hj])
      · intro j hj k hk; exact apart j (by simp [hj]) k (by simp [hk])
      · exact hn
    · intro x hx y hy
      obtain ⟨j, hj, hy⟩ := List.mem_flatMap.mp hy
      exact apart i (by simp) j (by simp [hj]) (fun e => hi (e ▸ hj)) x hx y hy

-- Keep the first source for each normalized block key, once for all trits.
namespace FirstOwner
variable {I K : Type} [DecidableEq K] (key : I → K)

def keep : List I → List I
  | [] => []
  | i :: xs => i :: ((keep xs).filter fun j => decide (key j ≠ key i))

theorem subset (xs : List I) {i : I} (h : i ∈ keep key xs) : i ∈ xs := by
  induction xs with
  | nil => simp [keep] at h
  | cons j xs ih =>
    simp only [keep, List.mem_cons, List.mem_filter] at h
    rcases h with e | ⟨h, _⟩
    · exact List.mem_cons.mpr (Or.inl e)
    · exact List.mem_cons.mpr (Or.inr (ih h))

theorem representative (xs : List I) (i : I) (hi : i ∈ xs) :
    ∃ j ∈ keep key xs, key j = key i := by
  induction xs with
  | nil => simp at hi
  | cons a xs ih =>
    rcases List.mem_cons.mp hi with e | hi
    · subst i
      exact ⟨a, by simp [keep], rfl⟩
    · obtain ⟨j, hj, he⟩ := ih hi
      by_cases h : key j = key a
      · exact ⟨a, by simp [keep], h.symm.trans he⟩
      · exact ⟨j, List.mem_cons.mpr (Or.inr (List.mem_filter.mpr ⟨hj, decide_eq_true h⟩)), he⟩

omit [DecidableEq K] in
private theorem filter_keys (xs : List I) (p : K → Bool) (h : (xs.map key).Nodup) :
    ((xs.filter fun i => p (key i)).map key).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hn, hd⟩ := List.nodup_cons.mp h
    cases hp : p (key x) with
    | false => simpa [hp] using ih hd
    | true =>
      simp only [List.filter_cons, hp]
      apply List.nodup_cons.mpr
      refine ⟨?_, ih hd⟩
      intro he
      obtain ⟨y, hy, he⟩ := List.mem_map.mp he
      exact hn (List.mem_map.mpr ⟨y, (List.mem_filter.mp hy).1, he⟩)

theorem unique_keys (xs : List I) : ((keep key xs).map key).Nodup := by
  induction xs with
  | nil => simp [keep]
  | cons a xs ih =>
    change (key a :: (((keep key xs).filter fun j => decide (key j ≠ key a)).map key)).Nodup
    apply List.nodup_cons.mpr
    refine ⟨?_, filter_keys key _ (fun k => decide (k ≠ key a)) ih⟩
    intro h
    obtain ⟨j, hj, he⟩ := List.mem_map.mp h
    exact (of_decide_eq_true (List.mem_filter.mp hj).2) he

theorem head_wins (i : I) (xs : List I) (j : I) (hj : j ∈ keep key (i :: xs))
    (same : key j = key i) : j = i := by
  rcases List.mem_cons.mp hj with e | h
  · exact e
  · have ne := (List.mem_filter.mp h).2
    exact ((of_decide_eq_true ne) same).elim

theorem coverage {S : Type} (xs : List I) (points : I → List S)
    (same : ∀ i ∈ xs, ∀ j ∈ xs, key i = key j → points i = points j) (s : S) :
    (∃ i ∈ keep key xs, s ∈ points i) ↔ ∃ i ∈ xs, s ∈ points i := by
  constructor
  · rintro ⟨i, hi, hs⟩
    exact ⟨i, subset key xs hi, hs⟩
  · rintro ⟨i, hi, hs⟩
    obtain ⟨j, hj, he⟩ := representative key xs i hi
    exact ⟨j, hj, (same j (subset key xs hj) i hi he).symm ▸ hs⟩

-- The same retained source list works for every trit. The premise requires
-- equality of the actual costed slices, including the source budget.
theorem coverage_trits {S : Type} (xs : List I) (points : I → Fin 81 → List S)
    (same : ∀ i ∈ xs, ∀ j ∈ xs, key i = key j → ∀ t, points i t = points j t)
    (t : Fin 81) (s : S) :
    (∃ i ∈ keep key xs, s ∈ points i t) ↔ ∃ i ∈ xs, s ∈ points i t :=
  coverage key xs (fun i => points i t) (fun i hi j hj h => same i hi j hj h t) s

end FirstOwner

-- Each key has one owner. Its slice can depend on the trit and budget.
-- The key is the normalized full centre block, so distinct keys certify
-- disjoint source states. The common physical edge separates the trits.
structure Slices (K : Type) where
  blocks : List K
  unique : blocks.Nodup
  key : State → K
  slice : Fin 81 → K → List State
  base : State
  common : ∀ t k, k ∈ blocks → ∀ s ∈ slice t k,
    (∀ i, Projection.edge i → s i = base i) ∧ key s = k
  distinct : ∀ t k, k ∈ blocks → (slice t k).Nodup
  base_inj : ∀ i j, Projection.edge i → Projection.edge j → base i = base j → i = j

namespace Slices
variable {K : Type} (a : Slices K)

def emit (t : Fin 81) (k : K) : List State := (a.slice t k).map (fun s => run s (word t))

def layer (t : Fin 81) : List State := a.blocks.flatMap (a.emit t)

def all (ts : List (Fin 81)) : List State := ts.flatMap a.layer

private theorem emit_nd (t : Fin 81) (k : K) (hk : k ∈ a.blocks) : (a.emit t k).Nodup :=
  map_nd _ _ (a.distinct t k hk) (run_injective _)

private theorem emit_apart (t : Fin 81) (k l : K) (hk : k ∈ a.blocks)
    (hl : l ∈ a.blocks) (hne : k ≠ l) {x y : State}
    (hx : x ∈ a.emit t k) (hy : y ∈ a.emit t l) : x ≠ y := by
  obtain ⟨s, hs, rfl⟩ := List.mem_map.mp hx
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hy
  intro eq
  have e := run_injective _ eq
  exact hne ((a.common t k hk s hs).2.symm.trans
    ((congrArg a.key e).trans (a.common t l hl v hv).2))

private theorem layer_nd (t : Fin 81) : (a.layer t).Nodup := by
  apply flat_nd _ _ (fun k hk => a.emit_nd t k hk) _ a.unique
  intro k hk l hl ne x hx y hy
  exact a.emit_apart t k l hk hl ne hx hy

private theorem layer_apart (u v : Fin 81) (ne : u ≠ v) {x y : State}
    (hx : x ∈ a.layer u) (hy : y ∈ a.layer v) : x ≠ y := by
  obtain ⟨k, hk, hx⟩ := List.mem_flatMap.mp hx
  obtain ⟨l, hl, hy⟩ := List.mem_flatMap.mp hy
  obtain ⟨s, hs, rfl⟩ := List.mem_map.mp hx
  obtain ⟨t, ht, rfl⟩ := List.mem_map.mp hy
  intro eq
  exact ne (separate s t a.base (a.common u k hk s hs).1 (a.common v l hl t ht).1
    a.base_inj eq)

theorem all_nd (ts : List (Fin 81)) (nd : ts.Nodup) : (a.all ts).Nodup := by
  apply flat_nd _ _ (fun t _ => a.layer_nd t) _ nd
  intro t ht u hu ne x hx y hy
  exact a.layer_apart t u ne hx hy

theorem all81_nd : (a.all (List.finRange 81)).Nodup :=
  a.all_nd _ (List.nodup_finRange 81)

theorem layer_count (t : Fin 81) : (a.layer t).length =
    (a.blocks.map fun k => (a.slice t k).length).sum := by
  simp only [layer, emit, List.length_flatMap, List.length_map]

theorem all_count (ts : List (Fin 81)) : (a.all ts).length =
    (ts.map fun t => (a.blocks.map fun k => (a.slice t k).length).sum).sum := by
  simp only [all, List.length_flatMap, layer_count]

-- Transport the entire union by one common continuation. In particular, do
-- not choose a different continuation for different owners when asserting a
-- common physical edge. The inverse recovers the original owner and trit.
def translated (ts : List (Fin 81)) (w : List Move) : List State :=
  (a.all ts).map (fun s => run s w)

theorem translated_nd (ts : List (Fin 81)) (w : List Move) (nd : ts.Nodup) :
    (a.translated ts w).Nodup :=
  map_nd _ _ (a.all_nd ts nd) (run_injective w)

theorem translated_count (ts : List (Fin 81)) (w : List Move) :
    (a.translated ts w).length =
      (ts.map fun t => (a.blocks.map fun k => (a.slice t k).length).sum).sum := by
  simp only [translated, List.length_map, a.all_count]

theorem translated_common {ts : List (Fin 81)} {w : List Move} {s : State}
    (hs : s ∈ a.translated ts w) :
    ∃ t ∈ ts, ∃ k ∈ a.blocks, ∃ v ∈ a.slice t k,
      s = run (run v (word t)) w ∧ a.key v = k ∧
      (∀ i, Projection.edge i → run v (word t) i = run a.base (word t) i) := by
  obtain ⟨u, hu, rfl⟩ := List.mem_map.mp hs
  obtain ⟨t, ht, hu⟩ := List.mem_flatMap.mp hu
  obtain ⟨k, hk, hu⟩ := List.mem_flatMap.mp hu
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hu
  refine ⟨t, ht, k, hk, v, hv, rfl, (a.common t k hk v hv).2, ?_⟩
  -- Equality on edge sites is preserved by a physical word.
  have aux : ∀ (z : List Move) (x y : State),
      (∀ i, Projection.edge i → x i = y i) →
      ∀ i, Projection.edge i → run x z i = run y z i := by
    intro z
    induction z with
    | nil => exact fun _ _ h => h
    | cons m z ih =>
      intro x y h
      apply ih
      intro i hi
      exact h _ ((Projection.stable false m i).1 hi)
  exact aux _ _ _ (a.common t k hk v hv).1

-- A joint B-distance table can price the completed endpoint directly.
-- This avoids charging a separate trip to the trit when the source word
-- already includes its B motion.
theorem all_covered_at (ts : List (Fin 81)) (n : Nat)
    (cost : ∀ t k, k ∈ a.blocks → ∀ s ∈ a.slice t k, within (run s (word t)) n) :
    ∀ s ∈ a.all ts, within s n := by
  intro s hs
  obtain ⟨t, ht, hs⟩ := List.mem_flatMap.mp hs
  obtain ⟨k, hk, hs⟩ := List.mem_flatMap.mp hs
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
  exact cost t k hk v hv

theorem all_covered (ts : List (Fin 81)) (n : Nat)
    (cost : ∀ t k, k ∈ a.blocks → ∀ s ∈ a.slice t k, within s (n - (word t).length))
    (budget : ∀ t ∈ ts, (word t).length ≤ n) : ∀ s ∈ a.all ts, within s n := by
  intro s hs
  obtain ⟨t, ht, hs⟩ := List.mem_flatMap.mp hs
  obtain ⟨k, hk, hs⟩ := List.mem_flatMap.mp hs
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
  have h := within_run (cost t k hk v hv) (word t)
  simpa only [Nat.sub_add_cancel (budget t ht)] using h

theorem translated_covered (ts : List (Fin 81)) (u : Fin 81) (n : Nat)
    (cost : ∀ t k, k ∈ a.blocks → ∀ s ∈ a.slice t k, within (run s (word t)) n) :
    ∀ s ∈ a.translated ts (word u), within s (n + (word u).length) := by
  intro s hs
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
  exact within_run (a.all_covered_at ts n cost v hv) (word u)

-- At a fixed second trit, all first-trit layers move together. The
-- resulting edge is common, even when several trits have the same image
-- after quotienting by symmetry. Count physical states here.
theorem translated_trit (ts : List (Fin 81)) (u : Fin 81) (nd : ts.Nodup) (n : Nat)
    (cost : ∀ t k, k ∈ a.blocks → ∀ s ∈ a.slice t k, within (run s (word t)) n) :
    (a.translated ts (word u)).Nodup ∧
    (a.translated ts (word u)).length = (a.all ts).length ∧
    (∀ s ∈ a.translated ts (word u), within s (n + (word u).length)) := by
  exact ⟨a.translated_nd ts _ nd, List.length_map .., a.translated_covered ts u n cost⟩

-- A single trit layer has a common physical edge. Translate it as a
-- whole before using the edge-orbit maximum theorem.
def shiftedLayer (t : Fin 81) (w : List Move) :=
  (a.layer t).map (fun s => run s w)

theorem shiftedLayer_spec (t : Fin 81) (w : List Move) :
    (a.shiftedLayer t w).Nodup ∧
    (a.shiftedLayer t w).length = (a.layer t).length ∧
    (∀ s ∈ a.shiftedLayer t w, ∀ i, Projection.edge i →
      s i = run (run a.base (word t)) w i) := by
  refine ⟨map_nd _ _ (a.layer_nd t) (run_injective w), List.length_map .., ?_⟩
  have preserve : ∀ (z : List Move) (x y : State),
      (∀ i, Projection.edge i → x i = y i) →
      ∀ i, Projection.edge i → run x z i = run y z i := by
    intro z
    induction z with
    | nil => exact fun _ _ h => h
    | cons m z ih =>
      intro x y h
      apply ih
      intro i hi
      exact h _ ((Projection.stable false m i).1 hi)
  intro s hs
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
  obtain ⟨k, hk, hv⟩ := List.mem_flatMap.mp hv
  change v ∈ (a.slice t k).map (fun z => run z (word t)) at hv
  obtain ⟨z, hz, he⟩ := List.mem_map.mp hv
  subst v
  exact preserve _ _ _ (preserve _ _ _ (a.common t k hk z hz).1)

theorem shiftedLayer_covered (t : Fin 81) (w : List Move) (n : Nat)
    (cost : ∀ k, k ∈ a.blocks → ∀ s ∈ a.slice t k, within (run s (word t)) n) :
    ∀ s ∈ a.shiftedLayer t w, within s (n + w.length) := by
  intro s hs
  obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
  obtain ⟨k, hk, hv⟩ := List.mem_flatMap.mp hv
  change v ∈ (a.slice t k).map (fun z => run z (word t)) at hv
  obtain ⟨z, hz, he⟩ := List.mem_map.mp hv
  subst v
  exact within_run (cost k hk z hz) w
end Slices

-- Convert already priced target slices into the common-edge specification.
-- The pullback is for counting only and adds no moves to the certificate.
namespace Priced

def agree (s t : State) : Prop := ∀ i, Projection.edge i → s i = t i

private theorem agree_run {s t : State} (h : agree s t) (w : List Move) :
    agree (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    apply ih
    intro i hi
    exact h _ ((Projection.stable false m i).1 hi)

private theorem back_append (u v : List Move) : back (u ++ v) = back v ++ back u := by
  induction u with
  | nil => simp [back]
  | cons m u ih => simp [back, ih, List.append_assoc]

private theorem back_back (u : List Move) : back (back u) = u := by
  have ii : ∀ m : Move, inverse (inverse m) = m := by decide +kernel
  induction u with
  | nil => rfl
  | cons m u ih => simp [back, back_append, ih, ii]

theorem undo_right (s : State) (w : List Move) : run (run s (back w)) w = s := by
  simpa only [back_back] using undo s (back w)

def pull (t : Fin 81) (s : State) := run s (back (word t))

theorem common_pull (t : Fin 81) (s base : State)
    (h : agree s (run base (word t))) : agree (pull t s) base := by
  simpa only [pull, undo] using agree_run h (back (word t))

structure Targets (K : Type) where
  blocks : List K
  unique : blocks.Nodup
  base : State
  target : Fin 81 → K → List State
  key : State → K
  edge : ∀ t k, k ∈ blocks → ∀ s ∈ target t k, agree s (run base (word t))
  owner : ∀ t k, k ∈ blocks → ∀ s ∈ target t k, key (pull t s) = k
  distinct : ∀ t k, k ∈ blocks → (target t k).Nodup
  base_inj : ∀ i j, Projection.edge i → Projection.edge j → base i = base j → i = j

namespace Targets
variable {K : Type} (a : Targets K)

def slices : Slices K where
  blocks := a.blocks
  unique := a.unique
  base := a.base
  key := a.key
  slice := fun t k => (a.target t k).map (pull t)
  common := by
    intro t k hk s hs
    obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
    exact ⟨common_pull t v a.base (a.edge t k hk v hv), a.owner t k hk v hv⟩
  distinct := by
    intro t k hk
    exact map_nd _ _ (a.distinct t k hk) (run_injective (back (word t)))
  base_inj := a.base_inj

theorem emit_exact (t : Fin 81) (k : K) : (a.slices.emit t k) = a.target t k := by
  unfold Slices.emit slices
  simp only [List.map_map]
  have eq : (fun s => run s (word t)) ∘ pull t = id := by
    funext s
    exact undo_right s (word t)
  change (a.target t k).map ((fun s => run s (word t)) ∘ pull t) = _
  rw [eq, List.map_id]

theorem layer_exact (t : Fin 81) : a.slices.layer t = a.blocks.flatMap (a.target t) := by
  change a.blocks.flatMap (a.slices.emit t) = _
  rw [show a.slices.emit t = a.target t from funext (a.emit_exact t)]

theorem all_exact : a.slices.all (List.finRange 81) =
    (List.finRange 81).flatMap (fun t => a.blocks.flatMap (a.target t)) := by
  unfold Slices.all
  rw [show a.slices.layer = (fun t => a.blocks.flatMap (a.target t)) from funext a.layer_exact]

theorem target_union_nd : ((List.finRange 81).flatMap fun t =>
    a.blocks.flatMap (a.target t)).Nodup := by
  simpa only [a.all_exact] using a.slices.all81_nd

theorem target_covered (n : Nat)
    (cost : ∀ t k, k ∈ a.blocks → ∀ s ∈ a.target t k, within s n) :
    ∀ s ∈ ((List.finRange 81).flatMap fun t => a.blocks.flatMap (a.target t)), within s n := by
  have h : ∀ t k, k ∈ a.slices.blocks → ∀ s ∈ a.slices.slice t k,
      within (run s (word t)) n := by
    intro t k hk s hs
    obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
    change within (run (pull t v) (word t)) n
    rw [show run (pull t v) (word t) = v from undo_right v (word t)]
    exact cost t k hk v hv
  simpa only [a.all_exact] using (a.slices.all_covered_at (List.finRange 81) n h)

end Targets
end Priced

#print axioms FirstOwner.coverage
#print axioms FirstOwner.coverage_trits
#print axioms FirstOwner.head_wins
#print axioms FirstOwner.unique_keys
#print axioms separate
#print axioms Slices.all_nd
#print axioms Slices.all81_nd
#print axioms Slices.all_count
#print axioms Slices.all_covered
#print axioms Slices.all_covered_at
#print axioms Priced.Targets.emit_exact
#print axioms Priced.Targets.target_union_nd
#print axioms Priced.Targets.target_covered
end Fto.Construct23.TritOwnership
