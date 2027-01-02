import GuardInterleaved
import SymmetryLegalTransfer
import PhysicalTipPairs
import FingerprintVerified

/-! Physical injectivity of a charged interleaved family. -/
namespace Fto.Construct23.InterleavedProduct
open Fto Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion

def agree (D : Site → Prop) (s t : State) : Prop :=
  ∀ i, D i → s i = t i

def stable (D : Site → Prop) : Prop :=
  ∀ m i, D i → D (src m i)

theorem agree_refl (D : Site → Prop) (s : State) : agree D s s :=
  fun _ _ => rfl

theorem agree_symm {D : Site → Prop} {s t : State} (h : agree D s t) :
    agree D t s := fun i hi => (h i hi).symm

theorem agree_trans {D : Site → Prop} {s t u : State}
    (h : agree D s t) (k : agree D t u) : agree D s u :=
  fun i hi => (h i hi).trans (k i hi)

theorem agree_run {D : Site → Prop} (hd : stable D) {s t : State}
    (h : agree D s t) (w : List Move) : agree D (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    exact ih (fun i hi => h (src m i) (hd m i hi))

/-- A common word cannot erase a difference on an invariant set of sites. -/
theorem agree_run_iff {D : Site → Prop} (hd : stable D) (s t : State)
    (w : List Move) : agree D (run s w) (run t w) ↔ agree D s t := by
  constructor
  · intro h
    have hh := agree_run hd h (back w)
    rwa [undo, undo] at hh
  · intro h
    exact agree_run hd h w

/-- The two outer words may have independent indices. The middle index
    can encode the representative and both trits. -/
def emit {Q X Y : Type} (s : State) (u : X → List Move)
    (v : Q → List Move) (w : Y → List Move) (q : Q) (x : X) (y : Y) : State :=
  run (run (run s (u x)) (v q)) (w y)

/-- To count physical states it suffices to recover the middle data from
    edges, the left index from a stable center side, and the right index
    from the final physical state. No freeness of repeated colors is
    assumed. The last two injectivity conditions must be established for
    the actual entrance and words. -/
theorem emit_injective {Q X Y : Type} (s : State)
    (u : X → List Move) (v : Q → List Move) (w : Y → List Move)
    (E D : Site → Prop) (he : stable E) (hd : stable D)
    (ue : ∀ t x, agree E (run t (u x)) t)
    (we : ∀ t y, agree E (run t (w y)) t)
    (wd : ∀ t y, agree D (run t (w y)) t)
    (edge : ∀ q q', agree E (run s (v q)) (run s (v q')) → q = q')
    (left : ∀ x x', agree D (run s (u x)) (run s (u x')) → x = x')
    (right : ∀ q x, Function.Injective (fun y => emit s u v w q x y)) :
    Function.Injective (fun z : (Q × X) × Y => emit s u v w z.1.1 z.1.2 z.2) := by
  have edge_emit (q : Q) (x : X) (y : Y) :
      agree E (emit s u v w q x y) (run s (v q)) :=
    agree_trans (we _ y) (agree_run he (ue s x) (v q))
  have side_emit (q : Q) (x : X) (y : Y) :
      agree D (emit s u v w q x y) (run (run s (u x)) (v q)) :=
    wd _ y
  rintro ⟨⟨q,x⟩,y⟩ ⟨⟨q',x'⟩,y'⟩ eq
  change emit s u v w q x y = emit s u v w q' x' y' at eq
  have eqE : agree E (emit s u v w q x y) (emit s u v w q' x' y') :=
    fun i _ => congrFun eq i
  have eqD : agree D (emit s u v w q x y) (emit s u v w q' x' y') :=
    fun i _ => congrFun eq i
  have hq : q = q' := edge _ _ (agree_trans (agree_symm (edge_emit q x y))
    (agree_trans eqE (edge_emit q' x' y')))
  subst q'
  have hx : x = x' := left _ _ ((agree_run_iff hd _ _ (v q)).mp
    (agree_trans (agree_symm (side_emit q x y))
      (agree_trans eqD (side_emit q x' y'))))
  subst x'
  have hy : y = y' := right q x eq
  subst y'
  rfl

/-- If the middle is recovered on edges and the left choice on an
    invariant centre side, the physical bodies before the right core
    are already distinct. This is the premise needed by MixedCornerBank. -/
theorem base_separate {Q X : Type} (s : State)
    (u : X → List Move) (v : Q → List Move)
    (E D : Site → Prop) (he : stable E) (hd : stable D)
    (eBase : ∀ i, E i → 24 ≤ i.val) (dBase : ∀ i, D i → 24 ≤ i.val)
    (ue : ∀ t x, agree E (run t (u x)) t)
    (edge : ∀ q q', agree E (run s (v q)) (run s (v q')) → q = q')
    (left : ∀ x x', agree D (run s (u x)) (run s (u x')) → x = x') :
    ∀ a b : Q × X,
      Fto.Fibre.sameBase (run (run s (u a.2)) (v a.1))
        (run (run s (u b.2)) (v b.1)) → a = b := by
  rintro ⟨q,x⟩ ⟨q',x'⟩ eq
  have ee : agree E (run (run s (u x)) (v q))
      (run (run s (u x')) (v q')) := fun i hi => eq i (eBase i hi)
  have de : agree D (run (run s (u x)) (v q))
      (run (run s (u x')) (v q')) := fun i hi => eq i (dBase i hi)
  have el (a : X) (b : Q) : agree E (run (run s (u a)) (v b)) (run s (v b)) :=
    agree_run he (ue s a) (v b)
  have hq : q = q' := edge q q'
    (agree_trans (agree_symm (el x q)) (agree_trans ee (el x' q')))
  subst q'
  have hx : x = x' := left x x' ((agree_run_iff hd _ _ (v q)).mp de)
  subst x'
  rfl

/-- A checkerboard right core can be priced and distinguished in labelled
    coordinates once, rather than checking its action on every entrance. -/
theorem emit_injective_checker {Q X Y : Type} (s : State) (hs : legal s)
    (u : X → List Move) (v : Q → List Move) (w : Y → List Fto.Algebra.Shift)
    (bSide : Bool)
    (hw : Function.Injective (fun y => Fto.Algebra.cWord (w y)))
    (E D : Site → Prop) (he : stable E) (hd : stable D)
    (ue : ∀ t x, agree E (run t (u x)) t)
    (we : ∀ t y, agree E (run t ((w y).map
      (if bSide then Fto.Construct23.CheckerSideSwap.bmove else Fto.Algebra.move))) t)
    (wd : ∀ t y, agree D (run t ((w y).map
      (if bSide then Fto.Construct23.CheckerSideSwap.bmove else Fto.Algebra.move))) t)
    (edge : ∀ q q', agree E (run s (v q)) (run s (v q')) → q = q')
    (left : ∀ x x', agree D (run s (u x)) (run s (u x')) → x = x') :
    Function.Injective (fun z : (Q × X) × Y =>
      emit s u v (fun y => (w y).map
        (if bSide then Fto.Construct23.CheckerSideSwap.bmove else Fto.Algebra.move))
        z.1.1 z.1.2 z.2) := by
  apply emit_injective s u v _ E D he hd ue we wd edge left
  intro q x
  cases bSide with
  | false =>
    exact Fto.Construct23.PhysicalTipPairs.right_shifts_injective
      _ (legal_run (legal_run hs (u x)) (v q)) w hw
  | true =>
    exact Fto.Construct23.PhysicalTipPairs.right_bshifts_injective
      _ (legal_run (legal_run hs (u x)) (v q)) w hw

/-- Distinct shell indices identify distinct labelled corner actions. -/
theorem shell_actions_injective {Y : Type} (w : Y → List Fto.Algebra.Shift)
    (c : Y → Fto.Shell.Index) (hc : ∀ y, Fto.Algebra.cWord (w y) = Fto.Shell.perm (c y))
    (hi : Function.Injective c) :
    Function.Injective (fun y => Fto.Algebra.cWord (w y)) := by
  intro a b hab
  apply hi
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Fto.Shell.perm (c a)) =
    Fto.Construct23.FingerprintFinite.key (Fto.Shell.perm (c b))
  rw [← hc a, ← hc b]
  exact congrArg Fto.Construct23.FingerprintFinite.key hab

/-- Every product member has a charged reverse solution from the
    solved frame. Budget filtering preserves the injectivity above. -/
theorem solved {Q X Y : Type} (r : Fin 12)
    (u : X → List Move) (v : Q → List Move) (w : Y → List Move)
    (q : Q) (x : X) (y : Y) (n : Nat)
    (cost : (u x).length + (v q).length + (w y).length ≤ n) :
    legal (emit (frame r) u v w q x y) ∧ within (emit (frame r) u v w q x y) n := by
  let path := (u x) ++ (v q) ++ (w y)
  have ep : emit (frame r) u v w q x y = run (frame r) path := by
    simp only [emit, path, run_append]
  rw [ep]
  refine ⟨legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal (frame_goal r)) _,
    back path, ?_, ?_⟩
  · simp only [back_length, path, List.length_append]
    omega
  · rw [undo]
    exact frame_goal r

def stateOf {Q X Y : Type} (s : State) (u : X → List Move)
    (v : Q → List Move) (w : Y → List Move) (z : (Q × X) × Y) : State :=
  emit s u v w z.1.1 z.1.2 z.2

def price {Q X Y : Type} (u : X → List Move) (v : Q → List Move)
    (w : Y → List Move) (z : (Q × X) × Y) : Nat :=
  (u z.1.2).length + (v z.1.1).length + (w z.2).length

/-- A price-filtered parameter bank yields that many distinct legal
    physical states. Injectivity is proved once for the ambient product,
    and only the selected parameters need a cost check. -/
theorem certified_list {Q X Y : Type} (r : Fin 12)
    (u : X → List Move) (v : Q → List Move) (w : Y → List Move)
    (inj : Function.Injective (stateOf (frame r) u v w))
    (zs : List ((Q × X) × Y)) (hn : zs.Nodup) (n : Nat)
    (cost : ∀ z ∈ zs, price u v w z ≤ n) :
    ((zs.map (stateOf (frame r) u v w)).Nodup ∧
      (zs.map (stateOf (frame r) u v w)).length = zs.length) ∧
      ∀ s ∈ zs.map (stateOf (frame r) u v w), legal s ∧ within s n := by
  refine ⟨⟨Fto.Construct23.GuardCoreOrbit.distinct_images zs _ hn inj, List.length_map _⟩, ?_⟩
  intro s hs
  obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hs
  exact solved r u v w z.1.1 z.1.2 z.2 n (cost z hz)

#print axioms emit_injective
#print axioms solved
end Fto.Construct23.InterleavedProduct
