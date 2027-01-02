import Fto.Lower.CornerLadder
import Fto.Lower.GlobalCheckerBBridge

namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalEdges GlobalCheckerBBridge Fto.LocalMoveRelations
open CornerLadder (Tip fst snd tag distinguish)
open Fto.Algebra (Shift)

def Reach (s t : State) := ∃ w : List Shift, run s (w.map bMove) = t
theorem here (s : State) : Reach s s := ⟨[],rfl⟩
theorem join {s t u : State} (h : Reach s t) (k : Reach t u) : Reach s u := by
  obtain ⟨w,rfl⟩ := h
  obtain ⟨v,rfl⟩ := k
  exact ⟨w++v,by rw [List.map_append,run_append]⟩

def gen (i : Fin 12) : List Shift :=
  let a := i.val / 3
  let b := if i.val % 3 < a then i.val % 3 else i.val % 3 + 1
  [Fin.ofNat 8 a,Fin.ofNat 8 b,Fin.ofNat 8 (a+4),Fin.ofNat 8 (b+4)]

def expand (w : List (Fin 12)) := (w.flatMap gen).map bMove
theorem stable (s : State) (w : List (Fin 12)) : row (run s (expand w)) = row s := by
  have step : ∀ i j, address ((gen i).map bMove) (site j) = site j := by decide +kernel
  induction w generalizing s with
  | nil => rfl
  | cons i w ih =>
    rw [expand,List.flatMap_cons,List.map_append,run_append]
    refine (ih _).trans ?_
    funext j
    simp only [row,run_apply,step]

def Sends (w : List (Fin 12)) (i j : Tip) : Prop :=
  address (expand w) (fst i) = fst j ∧ address (expand w) (snd i) = snd j
instance (w i j) : Decidable (Sends w i j) := by unfold Sends; infer_instance

theorem sends {w i j} (h : Sends w i j) (s : State) :
    tag (run s (expand w)) i = tag s j := by
  simp only [tag,run_apply,h.1,h.2]

def Bank (n : Nat) (fixed : List Tip) : Prop :=
  ∀ s : Position, ∃ f : Fin n → Position, Function.Injective f ∧
    (∀ i, row (f i).val = row s.val ∧ Reach s.val (f i).val) ∧
    ∀ i j, j ∈ fixed → tag (f i).val j = tag s.val j

theorem one (fixed : List Tip) : Bank 1 fixed := by
  intro s
  exact ⟨fun _ => s,fun i j _ => by omega,fun _ => ⟨rfl,here _⟩,fun _ _ _ => rfl⟩

theorem extend {n m : Nat} {fixed : List Tip} {probe : Tip}
    (w : Fin m → List (Fin 12)) (dest : Fin m → Tip)
    (inj : ∀ i j, dest i = dest j → i = j)
    (read : ∀ i, Sends (w i) probe (dest i))
    (keep : ∀ i, ∀ j ∈ fixed, Sends (w i) j j)
    (rest : Bank n (probe :: fixed)) : Bank (m*n) fixed := by
  intro s
  let t : Fin m → Position := fun i => ⟨_,legal_run s.property (expand (w i))⟩
  let f := fun i => Classical.choose (rest (t i))
  have cert := fun i => Classical.choose_spec (rest (t i))
  by_cases hn : n = 0
  · subst n; exact ⟨fun i => s,fun i j _ => by omega,fun _ => ⟨rfl,here _⟩,fun _ _ _ => rfl⟩
  haveI : NeZero n := ⟨hn⟩
  let x := fun i : Fin (m*n) => (⟨i.val / n, by
    apply (Nat.div_lt_iff_lt_mul (by omega)).mpr
    exact i.isLt⟩ : Fin m)
  let y := fun i : Fin (m*n) => Fin.ofNat n i.val
  have shows (i : Fin (m*n)) : tag (f (x i) (y i)).val probe = tag s.val (dest (x i)) :=
    ((cert _).2.2 _ probe (by simp)).trans (sends (read _) _)
  refine ⟨fun i => f (x i) (y i),?_,?_,?_⟩
  · intro i j eq
    have hx := inj _ _ (distinguish s ((shows i).symm.trans
      ((congrArg (fun p : Position => tag p.val probe) eq).trans (shows j))))
    change f (x i) (y i) = f (x j) (y j) at eq
    rw [hx] at eq
    have hy : y i = y j := (cert _).1 eq
    apply Fin.ext
    have hx' := congrArg Fin.val hx
    have hy' := congrArg Fin.val hy
    change i.val / n = j.val / n at hx'
    change i.val % n = j.val % n at hy'
    exact (Nat.mod_add_div i.val n).symm.trans (by rw [hx',hy',Nat.mod_add_div])
  · intro i
    have h := (cert (x i)).2.1 (y i)
    exact ⟨h.1.trans (stable s.val (w (x i))),join ⟨_,rfl⟩ h.2⟩
  · exact fun i j hj => ((cert _).2.2 _ j (by simp [hj])).trans (sends (keep _ _ hj) _)

end Fto.Lower.BlockLadder
