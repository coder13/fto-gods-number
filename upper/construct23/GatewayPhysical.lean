import GatewayKey

/-! Physical lift of balanced gateway routes. Numerical row and column
    identities are explicit premises, to be supplied by a checked route table. -/
noncomputable section
open scoped Classical
namespace Fto.Construct23.GatewayPhysical
open Fto Fto.Construct23.GatewayKey Fto.Construct23.BalancedTransport
open Fto.Construct23.ArrivalUnion

private theorem map_nodup {α β : Type} (f : α → β)
    (inj : Function.Injective f) (xs : List α) (nd : xs.Nodup) :
    (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.nodup_cons] at nd
    simp only [List.map_cons, List.nodup_cons]
    constructor
    · intro h
      obtain ⟨y,hy,he⟩ := List.mem_map.mp h
      exact nd.1 ((inj he) ▸ hy)
    · exact ih nd.2

theorem run_perm (xs : List State) (nd : xs.Nodup)
    (closed : ∀ x ∈ xs, ∀ w : List Move, run x w ∈ xs) (w : List Move) :
    (xs.map (fun x => run x w)).Perm xs := by
  classical
  have inj : Function.Injective (fun x : State => run x w) := by
    intro x y h
    have q := congrArg (fun z => run z (back w)) h
    simpa only [undo] using q
  apply (List.perm_ext_iff_of_nodup (map_nodup _ inj xs nd) nd).mpr
  intro y
  constructor
  · intro h
    obtain ⟨x,hx,rfl⟩ := List.mem_map.mp h
    exact closed x hx w
  · intro hy
    exact List.mem_map.mpr ⟨run y (back w), closed y hy _, undo_right y w⟩

/-- Each route is a physical word of at most two turns. The key alignment
    is checked at a single representative per route. The two weighted
    identities are about the source and destination keys, respectively.
    Good destinations carry an n-turn certificate. -/
theorem gateway_at {ρ : Type} (xs : List State) (nd : xs.Nodup)
    (closed : ∀ x ∈ xs, ∀ w : List Move, run x w ∈ xs)
    (rs : List ρ) (word : ρ → List Move) (units : ρ → Nat)
    (src dst : ρ → State) (good : State → Bool) (row col n radius : Nat)
    (lengths : ∀ r ∈ rs, (word r).length ≤ radius)
    (endpoints : ∀ r ∈ rs, key (run (src r) (word r)) = key (dst r))
    (solves : ∀ y ∈ xs, good y = true → within y n)
    (outgoing : ∀ x ∈ xs, total rs (fun r => if key x = key (src r) then units r else 0) = row)
    (incoming : ∀ x ∈ xs, good x = true →
      total rs (fun r => if key x = key (dst r) then units r else 0) = col) :
    col * xs.countP good ≤ row * xs.countP (fun x => decide (within x (radius + n))) := by
  classical
  apply fibres xs rs key (fun r => key (src r)) (fun r => key (dst r))
    (fun r x => run x (word r)) units (fun x => decide (within x (radius + n))) good row col
  · intro r hr
    exact run_perm xs nd closed (word r)
  · intro r hr x hx
    exact route_keys x (src r) (dst r) (word r) (endpoints r hr)
  · exact outgoing
  · exact incoming
  · intro x hx r hr hk hg
    have hy := solves _ (closed x hx (word r)) hg
    exact decide_eq_true (Fto.prepend hy (by have := lengths r hr; omega))

/-- Use the finite equality matrix for the numeric route checks. This
    removes function equality from the table-facing hypotheses. -/
theorem gateway_matrix {ρ : Type} (xs : List State) (nd : xs.Nodup)
    (closed : ∀ x ∈ xs, ∀ w : List Move, run x w ∈ xs)
    (rs : List ρ) (word : ρ → List Move) (units : ρ → Nat)
    (src dst : ρ → State) (good : State → Bool) (row col n radius : Nat)
    (lengths : ∀ r ∈ rs, (word r).length ≤ radius)
    (endpoints : ∀ r ∈ rs, matrix (run (src r) (word r)) = matrix (dst r))
    (solves : ∀ y ∈ xs, good y = true → within y n)
    (outgoing : ∀ x ∈ xs, total rs (fun r => if matrix x = matrix (src r) then units r else 0) = row)
    (incoming : ∀ x ∈ xs, good x = true →
      total rs (fun r => if matrix x = matrix (dst r) then units r else 0) = col) :
    col * xs.countP good ≤ row * xs.countP (fun x => decide (within x (radius + n))) := by
  classical
  apply gateway_at xs nd closed rs word units src dst good row col n radius lengths
  · intro r hr
    exact (matrix_iff _ _).mp (endpoints r hr)
  · exact solves
  · intro x hx
    simpa only [matrix_iff] using outgoing x hx
  · intro x hx hg
    simpa only [matrix_iff] using incoming x hx hg

theorem run_bounded (x : State) (w : List Move) (hx : ∀ i, x i < 60) :
    ∀ i, run x w i < 60 := by
  induction w generalizing x with
  | nil => exact hx
  | cons m w ih => exact ih (step x m) (fun i => hx (src m i))

/-- Symmetric routes may finish in a transformed frame. A route must
    preserve the physical inventory, reflect key equality, and pull back
    certificates at unchanged cost. Only the move word is charged. -/
theorem gateway_sym {ρ : Type} (xs : List State) (nd : xs.Nodup)
    (closed : ∀ x ∈ xs, ∀ w : List Move, run x w ∈ xs)
    (rs : List ρ) (word : ρ → List Move) (sym : ρ → State → State)
    (units : ρ → Nat) (src dst : ρ → State) (good : State → Bool)
    (row col n radius : Nat)
    (lengths : ∀ r ∈ rs, (word r).length ≤ radius)
    (sym_perm : ∀ r ∈ rs, (xs.map (sym r)).Perm xs)
    (bounds : ∀ x ∈ xs, ∀ i, x i < 60)
    (src_bounds : ∀ r ∈ rs, ∀ i, src r i < 60)
    (sym_keys : ∀ r ∈ rs, ∀ x y, (∀ i, x i < 60) → (∀ i, y i < 60) →
      (key (sym r x) = key (sym r y) ↔ key x = key y))
    (pull : ∀ r ∈ rs, ∀ x, within (sym r x) n → within x n)
    (endpoints : ∀ r ∈ rs, key (sym r (run (src r) (word r))) = key (dst r))
    (solves : ∀ y ∈ xs, good y = true → within y n)
    (outgoing : ∀ x ∈ xs, total rs (fun r => if key x = key (src r) then units r else 0) = row)
    (incoming : ∀ x ∈ xs, good x = true →
      total rs (fun r => if key x = key (dst r) then units r else 0) = col) :
    col * xs.countP good ≤ row * xs.countP (fun x => decide (within x (radius + n))) := by
  apply fibres xs rs key (fun r => key (src r)) (fun r => key (dst r))
    (fun r x => sym r (run x (word r))) units
    (fun x => decide (within x (radius + n))) good row col
  · intro r hr
    have h := (run_perm xs nd closed (word r)).map (sym r)
    simpa only [List.map_map, Function.comp_def] using h.trans (sym_perm r hr)
  · intro r hr x hx
    rw [← endpoints r hr, sym_keys r hr _ _
      (run_bounded x _ (bounds x hx)) (run_bounded _ _ (src_bounds r hr)), key_run_iff]
  · exact outgoing
  · exact incoming
  · intro x hx r hr hk hg
    have hm : sym r (run x (word r)) ∈ xs := by
      have h := sym_perm r hr
      exact h.mem_iff.mp (List.mem_map.mpr ⟨_, closed x hx _, rfl⟩)
    have hy := pull r hr _ (solves _ hm hg)
    exact decide_eq_true (Fto.prepend hy (by have := lengths r hr; omega))

/-- Instantiate the pullback obligation with an inverse symmetry.
    The inverse identity must hold on the complete physical state. -/
theorem symmetry_pull {x : State} {n : Nat} (a b : Fto.Symmetry.Index)
    (bounded : ∀ i, Fto.Symmetry.act a x i < 60)
    (inverse_eq : Fto.Symmetry.act b (Fto.Symmetry.act a x) = x)
    (h : within (Fto.Symmetry.act a x) n) : within x n := by
  have q := Fto.Symmetry.expand bounded h b
  rwa [inverse_eq] at q

#print axioms gateway_matrix
#print axioms symmetry_pull
#print axioms gateway_sym
#print axioms gateway_at
end Fto.Construct23.GatewayPhysical
