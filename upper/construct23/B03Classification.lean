import B03ClassData

/-! Physical checking of the finite native B03 predecessor classification. -/
namespace Fto.Construct23.B03Classification
open Fto Fto.Construct23.B03Predecessors Fto.Construct23.B03Puncture
open Fto.Construct23.B03ClassData Fto.Construct23.Guard221Symmetry
open Fto.Construct23.SymmetryLegalTransfer

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def two (a b : Option Move) : List Move := a.toList ++ b.toList
def code : Option Move → Nat
  | none => 0
  | some m => m.val + 1
def entry (a b : Option Move) : Entry :=
  (row (code a)).getD (code b) ⟨[], (0,0), 0, 0, none⟩

def fingerprint (s : State) : Nat :=
  s 24 + 64 * s 28 + 4096 * s 25 + 262144 * s 30 + 16777216 * s 22

def endpoint (a b : Option Move) : State :=
  Symmetry.act (entry a b).sym (run (run y03 (two a b)) (entry a b).word)

private def packed (n : Nat) : State := fun i => (n >>> (8*i.val)) % 256
private theorem y_packed : y03 = packed
    0x2b2b2a2a2b282925242a2827282727262425262529262924191823211c1f1b1d22201a1e030107050401030002040006010402070305060007020605 := by
  funext i
  exact y03_literal i
private theorem b_packed : b03 = packed
    0x272b2a28272a25242927282b2b282a2426292525242926261c202322181e1f1d211a1b19070503010702060502040006000305060701040204010300 := by
  funext i
  exact literal03 i

-- Checkpoint: orbit fingerprint.
theorem orbit_key (a : Symmetry.Index) :
    banned (fingerprint (Symmetry.act a b03)) = true := by
  rw [b_packed]
  exact (by decide +kernel : ∀ r : Fin 12, ∀ c : Fin 48,
    banned (fingerprint (Symmetry.act (r,c) (packed
      0x272b2a28272a25242927282b2b282a2426292525242926261c202322181e1f1d211a1b19070503010702060502040006000305060701040204010300))) = true) a.1 a.2

private theorem act_zero {s : State} (hs : ∀ i, s i < 60) :
    Symmetry.act (0,0) s = s := by
  funext i
  change Symmetry.col (0,0) (s (Symmetry.pos (0,0) i)) = s i
  rw [(by decide +kernel : ∀ j : Site, Symmetry.pos (0,0) j = j) i]
  exact (by decide +kernel : ∀ j : Site, Symmetry.col (0,0) j.val = j.val) ⟨s i, hs i⟩

private def decode (i : Fin 17) : Option Move :=
  if i.val = 0 then none else some (Fin.ofNat 16 (i.val-1))

private def encode : Option Move → Fin 17
  | none => 0
  | some m => ⟨m.val+1, by have := m.isLt; omega⟩

private theorem decode_encode (a : Option Move) : decode (encode a) = a := by
  cases a with
  | none => rfl
  | some m =>
    simp only [decode, encode]
    simp

-- Checkpoint: finite entry checks.
private theorem entry_length (a b : Option Move) :
    (entry a b).bypass = none → (entry a b).word.length ≤ 2 := by
  have h : ∀ i j : Fin 17, (entry (decode i) (decode j)).bypass = none →
      (entry (decode i) (decode j)).word.length ≤ 2 := by decide +kernel
  simpa only [decode_encode] using h (encode a) (encode b)

private theorem entry_key (a b : Option Move) :
    (entry a b).bypass = none → banned (entry a b).fingerprint = false := by
  have h : ∀ i j : Fin 17, (entry (decode i) (decode j)).bypass = none →
      banned (entry (decode i) (decode j)).fingerprint = false := by decide +kernel
  simpa only [decode_encode] using h (encode a) (encode b)

private def PhysicalAt (s : State) (a b : Option Move) : Prop :=
  match (entry a b).bypass with
  | some k => ∀ i : Site, run s (two a b) i = bypassState k i
  | none =>
    let t := Symmetry.act (entry a b).sym
      (run (run s (two a b)) (entry a b).word)
    (∀ i : Fin 12, t (GuardSideCodec.slot false i) =
      (nativeSlices (entry a b).slice).colors i) ∧
      fingerprint t = (entry a b).fingerprint

private instance (s : State) (a b : Option Move) : Decidable (PhysicalAt s a b) := by
  unfold PhysicalAt
  split <;> infer_instance

private theorem entry_physical (a b : Option Move) : PhysicalAt y03 a b := by
  rw [y_packed]
  have h : ∀ i j : Fin 17, PhysicalAt
      (packed 0x2b2b2a2a2b282925242a2827282727262425262529262924191823211c1f1b1d22201a1e030107050401030002040006010402070305060007020605)
      (decode i) (decode j) := by decide +kernel
  simpa only [decode_encode] using h (encode a) (encode b)

private theorem not_orbit {s : State}
    (h : banned (fingerprint s) = false) : ¬ orbit03 s := by
  rintro ⟨a, ha⟩
  have hh := orbit_key a
  rw [ha, h] at hh
  contradiction

private theorem classify_two (a b : Option Move) :
    (∃ k : Fin 6, run y03 (two a b) = bypassState k) ∨
      ∃ t, entrance (run y03 (two a b)) t ∧
        selected nativeSlices t ∧ ¬ orbit03 t := by
  have hp := entry_physical a b
  unfold PhysicalAt at hp
  cases he : (entry a b).bypass with
  | some k =>
    rw [he] at hp
    exact Or.inl ⟨k, funext hp⟩
  | none =>
    rw [he] at hp
    change (∀ i : Fin 12, endpoint a b (GuardSideCodec.slot false i) =
      (nativeSlices (entry a b).slice).colors i) ∧
      fingerprint (endpoint a b) = (entry a b).fingerprint at hp
    right
    have hl : legal (run y03 (two a b)) := legal_run legal_y03 _
    have ha : entrance (run y03 (two a b)) (endpoint a b) := by
      refine ⟨(entry a b).word, entry_length a b he, (0,0), (entry a b).sym, ?_⟩
      rw [act_zero (Symmetry.legal_labels (legal_run hl _))]
      rfl
    have hn : banned (fingerprint (endpoint a b)) = false := by
      rw [hp.2]
      exact entry_key a b he
    exact ⟨_, ha, ⟨(entry a b).slice, hp.1⟩, not_orbit hn⟩

/-- The concrete native classification, checked against the full physical
    model. The global access and outside-orbit 21-turn supply are premises. -/
theorem classification (v : List Move) (hv : v.length ≤ 2) :
    (∃ k : Fin 6, run y03 v = bypassState k) ∨
      ∃ t, entrance (run y03 v) t ∧ selected nativeSlices t ∧ ¬ orbit03 t := by
  cases v with
  | nil => exact classify_two none none
  | cons m v =>
    cases v with
    | nil => exact classify_two (some m) none
    | cons n v =>
      have h : v = [] := by
        cases v with
        | nil => rfl
        | cons p v => simp at hv
      subst v
      exact classify_two (some m) (some n)

theorem upper_B03_checked
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected nativeSlices t)
    (solve : ∀ s, legal s → selected nativeSlices s → ¬ orbit03 s → within s 21) :
    upper 23 := upper_of_classification access solve classification

#print axioms classification
#print axioms upper_B03_checked
end Fto.Construct23.B03Classification
