import Fto.Symmetry

namespace Fto.Canonical

open Symmetry (Rotation Relabeling)

private def site (i : Fin 4) : Site := Fin.ofNat 60 i.val

/-- The corner on the native sites 0 through 3 has its solved orientation. -/
def fixed (s : State) : Prop := ∀ i : Fin 4, s (site i) = solved (site i)

private def transportRow : Nat → Nat
  | 0 => 0x70a09080405000b03020106
  | 1 => 0xb060a080109050403070200
  | 2 => 0x80a0b090706050401020003
  | 3 => 0xb07090805040a0203060100
  | 4 => 0x60a00080901050403020b07
  | 5 => 0xb0309050706020a04080100
  | 6 => 0x30a090407060b0005020108
  | 7 => 0xb0802010706050409030a00
  | 8 => 0x40a09080b00060703020105
  | 9 => 0xb090608020a050403010700
  | 10 => 0x90a080b0706050400020301
  | 11 => 0xb0509080a02070603040100
  | 12 => 0x10a0708000b050403020609
  | 13 => 0xb040902070608030a050100
  | 14 => 0x50a0900070603080b020104
  | 15 => 0xb01030a0706050402090800
  | _ => 0

private def relabelWord : Nat → List Orbit.Generator
  | 0 => []
  | 1 => [2]
  | 2 => [3]
  | 3 => [4]
  | 4 => [5]
  | 5 => [2, 2]
  | 6 => [2, 3]
  | 7 => [2, 4]
  | 8 => [2, 5]
  | 9 => [3, 2]
  | 10 => [3, 4]
  | 11 => [3, 5]
  | 12 => [4, 2]
  | 13 => [4, 5]
  | 14 => [5, 2]
  | 15 => [5, 4]
  | 16 => [2, 2, 3]
  | 17 => [2, 2, 5]
  | 18 => [2, 3, 2]
  | 19 => [2, 3, 4]
  | 20 => [2, 3, 5]
  | 21 => [2, 4, 5]
  | 22 => [2, 5, 2]
  | 23 => [2, 5, 4]
  | 24 => [3, 2, 2]
  | 25 => [3, 2, 3]
  | 26 => [3, 2, 4]
  | 27 => [3, 4, 2]
  | 28 => [4, 2, 3]
  | 29 => [4, 2, 5]
  | 30 => [4, 5, 2]
  | 31 => [5, 2, 2]
  | 32 => [5, 2, 3]
  | 33 => [5, 2, 4]
  | 34 => [2, 2, 3, 2]
  | 35 => [2, 2, 5, 2]
  | 36 => [2, 2, 5, 4]
  | 37 => [2, 3, 2, 2]
  | 38 => [2, 3, 2, 4]
  | 39 => [2, 3, 4, 2]
  | 40 => [2, 4, 5, 2]
  | 41 => [2, 5, 2, 3]
  | 42 => [3, 2, 3, 4]
  | 43 => [3, 2, 4, 5]
  | 44 => [4, 5, 2, 3]
  | 45 => [2, 2, 3, 2, 4]
  | 46 => [2, 2, 5, 2, 3]
  | 47 => [2, 4, 5, 2, 3]
  | _ => []

private def transport (m : Move) (r : Rotation) : Rotation :=
  Fin.ofNat 12 ((transportRow m.val >>> (8*r.val)) % 256)

set_option maxRecDepth 8192
set_option maxHeartbeats 100000000

private theorem move_site : ∀ m r (i : Fin 4),
    src m (Symmetry.pos (r,0) (site i)) = Symmetry.pos (transport m r,0) (site i) := by
  decide +kernel

private theorem transport_inverse : ∀ m r, transport (inverse m) (transport m r) = r := by
  decide +kernel

private theorem fixed_move (s : State) (m : Move) (r : Rotation) :
    fixed (Symmetry.act (r,0) (step s m)) ↔ fixed (Symmetry.act (transport m r,0) s) := by
  unfold fixed Symmetry.act step Symmetry.col
  simp only [move_site]

/-- A representative has exactly one rotation for a given relabeling. -/
def Unique (s : State) (c : Relabeling) : Prop :=
  ∃ r : Rotation, fixed (Symmetry.act (r,c) s) ∧
    ∀ r' : Rotation, fixed (Symmetry.act (r',c) s) → r' = r

private theorem solved_fixed : ∀ r : Rotation,
    fixed (Symmetry.act (r,0) solved) ↔ r = 0 := by
  unfold fixed
  decide +kernel

private theorem unique_step {s : State} (h : Unique s 0) (m : Move) : Unique (step s m) 0 := by
  obtain ⟨r, hr, h⟩ := h
  refine ⟨transport (inverse m) r, (fixed_move _ _ _).mpr ?_, ?_⟩
  · have he := transport_inverse (inverse m) r
    have hi : inverse (inverse m) = m := (by decide +kernel : ∀ a, inverse (inverse a) = a) m
    rw [hi] at he
    rwa [he]
  · intro r' hr'
    have he := h _ ((fixed_move _ _ _).mp hr')
    rw [← he, transport_inverse]

private theorem unique_rotation {s : State} (h : legal s) : Unique s 0 := by
  obtain ⟨w, rfl⟩ := h
  suffices ∀ (w : List Move) (t : State), Unique t 0 → Unique (run t w) 0 by
    exact this w solved ⟨0, (solved_fixed 0).mpr rfl, fun r hr => (solved_fixed r).mp hr⟩
  intro w
  induction w with
  | nil => exact fun _ ht => ht
  | cons m w ih => exact fun t ht => ih (step t m) (unique_step ht m)

private def trace (a : Symmetry.Index) (w : List Orbit.Generator) : Symmetry.Index :=
  w.foldl Symmetry.next a

private theorem relabel_certificate : ∀ c : Relabeling,
    trace (0,0) (relabelWord c.val) = (0,c) ∧
      ∀ k ∈ relabelWord c.val, 2 ≤ (k : Orbit.Generator).val := by
  unfold trace
  decide +kernel

private theorem col_id : ∀ i : Site, Symmetry.col (0,0) i.val = i.val := by decide +kernel
private theorem pos_id : ∀ i : Site, Symmetry.pos (0,0) i = i := by decide +kernel

private theorem act_id {s : State} (h : ∀ i, s i < 60) : Symmetry.act (0,0) s = s := by
  funext i
  change Symmetry.col (0,0) (s (Symmetry.pos (0,0) i)) = s i
  rw [pos_id]
  exact col_id ⟨s i, h i⟩

private theorem relabel_generator (k : Orbit.Generator) (hk : 2 ≤ k.val) {s : State}
    (hs : legal s) : legal (Orbit.act k s) := by
  obtain ⟨w, rfl⟩ := hs
  have hfix : Orbit.act k solved = solved := funext
    ((by decide +kernel : ∀ (g : Orbit.Generator), 2 ≤ g.val → ∀ i, Orbit.act g solved i = solved i)
      k hk)
  exact ⟨w.map (Orbit.mv k), by rw [Orbit.equiv, hfix]⟩

private theorem legal_trace {s : State} (hs : ∀ i, s i < 60)
    (w : List Orbit.Generator) (a : Symmetry.Index) (h : legal (Symmetry.act a s))
    (hw : ∀ k ∈ w, 2 ≤ k.val) : legal (Symmetry.act (trace a w) s) := by
  induction w generalizing a with
  | nil => exact h
  | cons k w ih =>
    refine ih (Symmetry.next a k) ?_ (fun j hj => hw j (List.mem_cons_of_mem _ hj))
    rw [Symmetry.next_act hs]
    exact relabel_generator k (hw k List.mem_cons_self) h

/-- The simultaneous position and colour change of a legal state is legal. -/
theorem legal_relabel {s : State} (hs : legal s) (c : Relabeling) :
    legal (Symmetry.act (0,c) s) := by
  rw [← (relabel_certificate c).1]
  exact legal_trace (Symmetry.legal_labels hs) _ _ (by rwa [act_id (Symmetry.legal_labels hs)])
    (relabel_certificate c).2

private theorem drop_identities (x : Site) (outer first second : Site → Site)
    (hfirst : ∀ i, first i = i) (hsecond : ∀ i, second i = i) :
    outer x = outer (first (second x)) := by
  rw [hfirst, hsecond]

private theorem position_factors (r : Rotation) (c : Relabeling) (i : Site) :
    Symmetry.pos (r,c) i = Symmetry.pos (0,c) (Symmetry.pos (r,0) i) := by
  unfold Symmetry.pos
  dsimp only
  apply drop_identities <;> decide +kernel

private theorem action_factors {s : State} (hs : legal s) (r : Rotation) (c : Relabeling) :
    Symmetry.act (r,c) s = Symmetry.act (r,0) (Symmetry.act (0,c) s) := by
  funext i
  change Symmetry.col (r,c) (s (Symmetry.pos (r,c) i)) =
    Symmetry.col (0,0) (Symmetry.act (0,c) s (Symmetry.pos (r,0) i))
  rw [position_factors]
  exact (col_id ⟨_, Symmetry.legal_labels (legal_relabel hs c) _⟩).symm

/-- For every legal representative and each of the 48 relabelings,
exactly one of the 12 rotations yields the canonical corner. -/
theorem unique {s : State} (hs : legal s) (c : Relabeling) : Unique s c := by
  obtain ⟨r, hr, hunique⟩ := unique_rotation (legal_relabel hs c)
  refine ⟨r, ?_, ?_⟩
  · rwa [action_factors hs]
  · intro r' hr'
    rw [action_factors hs] at hr'
    exact hunique r' hr'

/-- The retained indices of the 576-entry table, with repeated images allowed. -/
abbrev Retained (s : State) := {a : Symmetry.Index // fixed (Symmetry.act a s)}

/-- Projection onto relabelings has a two-sided inverse on retained indices. -/
theorem exactly48 {s : State} (hs : legal s) :
    ∃ select : Relabeling → Retained s,
      (∀ c, (select c).val.2 = c) ∧ ∀ a : Retained s, select a.val.2 = a := by
  classical
  let rotation (c : Relabeling) := Classical.choose (unique hs c)
  have spec (c : Relabeling) := Classical.choose_spec (unique hs c)
  refine ⟨fun c => ⟨(rotation c,c), (spec c).1⟩, fun _ => rfl, ?_⟩
  intro a
  apply Subtype.ext
  exact Prod.ext ((spec a.val.2).2 a.val.1 a.property).symm rfl

/-- The retained indices give all canonical images in the native symmetry orbit. -/
theorem orbit_iff {s t : State} (hs : legal s) :
    Orbit.From (· = s) t ∧ fixed t ↔ ∃ a : Retained s, Symmetry.act a.val s = t := by
  rw [Symmetry.orbit_iff (Symmetry.legal_labels hs)]
  constructor
  · rintro ⟨⟨a, rfl⟩, hf⟩
    exact ⟨⟨a, hf⟩, rfl⟩
  · rintro ⟨a, rfl⟩
    exact ⟨⟨a.val, rfl⟩, a.property⟩

end Fto.Canonical
