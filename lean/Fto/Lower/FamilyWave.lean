import Fto.Lower.Batch

/-! Endpoints of a factorized path search. Each block stores two lists of
halves. Compatibility is an intersection of their boundary masks. The
representative that supplies a bit need not be the representative whose
site action we retain. -/
namespace Fto.Lower.FamilyWave

variable {A B C T : Type}

def pulls (w : List Move) : Site → Site :=
  w.foldl (fun p m => p ∘ src m) id

theorem pullback (w : List Move) (x : State) : run x w = x ∘ pulls w := by
  suffices h : ∀ (p : Site → Site) (v : List Move),
      run (x ∘ p) v = x ∘ v.foldl (fun q m => q ∘ src m) p from h id w
  intro p v
  induction v generalizing p with
  | nil => rfl
  | cons m v ih => exact ih (p ∘ src m)

/-- Two sites may share a label only if all colour rows agree there. -/
def Separates (colour : A → State) (label : Site → T) :=
  ∀ i j, label i = label j → ∀ a, colour a i = colour a j

/-- Membership in the product before grouping. -/
def Raw (colour : A → State) (perm : B → Site → Site)
    (left : A → C → Prop) (right : B → C → Prop) (x : State) :=
  ∃ a b c, left a c ∧ right b c ∧ x = colour a ∘ perm b

/-- Union the masks within each equivalence class independently. -/
def Grouped (colour : A → State) (perm : B → Site → Site)
    (left : A → C → Prop) (right : B → C → Prop) (label : Site → T) (x : State) :=
  ∃ a b c, (∃ i, colour i = colour a ∧ left i c) ∧
    (∃ j, label ∘ perm j = label ∘ perm b ∧ right j c) ∧ x = colour a ∘ perm b

theorem exact (colour : A → State) (perm : B → Site → Site)
    (left : A → C → Prop) (right : B → C → Prop) (label : Site → T)
    (safe : Separates colour label) (x : State) :
    Grouped colour perm left right label x ↔ Raw colour perm left right x := by
  constructor
  · rintro ⟨a,b,c,⟨i,e,hi⟩,⟨j,f,hj⟩,rfl⟩
    refine ⟨i,j,c,hi,hj,?_⟩
    rw [e]
    funext s
    exact safe (perm b s) (perm j s) (congrFun f.symm s) a
  · rintro ⟨a,b,c,ha,hb,rfl⟩
    exact ⟨a,b,c,⟨a,rfl,ha⟩,⟨b,rfl,hb⟩,rfl⟩

variable (p : A → List Move) (q : B → List Move) (f : B → Fin 12)
    (left : A → C → Prop) (right : B → C → Prop)

theorem forward (label : Site → T)
    (safe : Separates (fun b => run (Orbit.frame (f b)) (undo (q b))) label) (x : State) :
    Grouped (fun b => run (Orbit.frame (f b)) (undo (q b)))
      (fun a => pulls (undo (p a))) right left label x ↔
    ∃ a b c, left a c ∧ right b c ∧ run x (p a ++ q b) = Orbit.frame (f b) := by
  rw [exact _ _ _ _ _ safe]
  have eq (a : A) (b : B) :
      run x (p a ++ q b) = Orbit.frame (f b) ↔
      x = run (Orbit.frame (f b)) (undo (q b)) ∘ pulls (undo (p a)) := by
    rw [run_append, run_eq, run_eq, ← pullback]
  constructor
  · rintro ⟨b,a,c,hb,ha,h⟩
    exact ⟨a,b,c,ha,hb,(eq a b).mpr h⟩
  · rintro ⟨a,b,c,ha,hb,h⟩
    exact ⟨b,a,c,hb,ha,(eq a b).mp h⟩

theorem reverse (label : Site → T)
    (safe : Separates (fun a => run solved (p a)) label) (x : State) :
    Grouped (fun a => run solved (p a)) (fun b => pulls (q b)) left right label x ↔
      ∃ a b c, left a c ∧ right b c ∧ x = run solved (p a ++ q b) := by
  rw [exact _ _ _ _ _ safe]
  simp only [Raw,run_append]
  simp only [pullback]

#print axioms forward
#print axioms reverse

/-- Test the noncorner coordinates before composing any corner permutation.
This identity applies to the entire family, including all 11,520 corners. -/
theorem forward_body (target : State) (p q : List Move) (r : Fin 12) :
    body (run (Orbit.frame r) (undo (p ++ q))) = body target ↔
    run (body target) p = body (run (Orbit.frame r) (undo q)) := by
  have split : undo (p ++ q) = undo q ++ undo p := by simp [undo]
  rw [split, run_append, body_run (run (Orbit.frame r) (undo q)) (undo p),
      run_eq (body target) _ p]
  exact eq_comm

theorem reverse_body (target : State) (p q : List Move) :
    body (run solved (p ++ q)) = body target ↔
    run (body target) (undo q) = body (run solved p) := by
  rw [run_append, body_run (run solved p) q,
      run_eq (body (run solved p)) _ q]
  exact eq_comm

#print axioms forward_body
#print axioms reverse_body

/-- The permitted relabellings can be the two independent colour
permutations, or any smaller set. A hit still has its actual labels. -/
def colourMatch (allowed : (Nat → Nat) → Prop) (target row : State) : Prop :=
  ∃ ρ, allowed ρ ∧ row = ρ ∘ target

theorem transport (allowed : (Nat → Nat) → Prop) (t y : State) (p : List Move) :
    colourMatch allowed t (run y (undo p)) ↔ colourMatch allowed (run t p) y := by
  unfold colourMatch
  apply exists_congr
  intro ρ
  have comm : run (ρ ∘ t) p = ρ ∘ run t p := by
    rw [pullback,pullback]
    rfl
  rw [← comm, eq_comm (a := y), run_eq (ρ ∘ t) y p, eq_comm (a := ρ ∘ t)]

theorem forward_palette (allowed : (Nat → Nat) → Prop) (t : State)
    (p q : List Move) (r : Fin 12) :
    colourMatch allowed (body t) (body (run (Orbit.frame r) (undo (p ++ q)))) ↔
    colourMatch allowed (run (body t) p) (body (run (Orbit.frame r) (undo q))) := by
  have split : undo (p ++ q) = undo q ++ undo p := by simp [undo]
  rw [split, run_append, body_run (run (Orbit.frame r) (undo q)) (undo p), transport]

theorem reverse_palette (allowed : (Nat → Nat) → Prop) (t : State) (p q : List Move) :
    colourMatch allowed (body t) (body (run solved (p ++ q))) ↔
    colourMatch allowed (run (body t) (undo q)) (body (run solved p)) := by
  rw [run_append, body_run (run solved p) q]
  simpa only [undo_undo] using transport allowed (body t) (body (run solved p)) (undo q)

#print axioms forward_palette
#print axioms reverse_palette

/-- Prefixes with the same site action on edges can share a block
lookup for every input edge row. Only the lookup is shared. -/
theorem edge_lookup (p q : List Move)
    (same : ∀ i : Site, 24 ≤ i.val → i.val < 36 → pulls p i = pulls q i)
    (x : State) (i : Site) (lo : 24 ≤ i.val) (hi : i.val < 36) :
    run x p i = run x q i := by
  rw [pullback, pullback]
  exact congrArg x (same i lo hi)

/-- In a shared-frame block, reinterpret the canonical suffix by a
recolouring selected by the prefix. The actual ending frame is checked. -/
theorem frame_transport (p q : List Move) (r s : Fin 12) (ρ : Nat → Nat)
    (ok : ρ ∘ Orbit.frame r = Orbit.frame s) :
    ρ ∘ run (run (Orbit.frame r) (undo q)) (undo p) =
      run (Orbit.frame s) (undo (p ++ q)) := by
  have split : undo (p ++ q) = undo q ++ undo p := by simp [undo]
  rw [split, ← ok, ← run_append, pullback, pullback]
  rfl

#print axioms edge_lookup
#print axioms frame_transport
end Fto.Lower.FamilyWave
