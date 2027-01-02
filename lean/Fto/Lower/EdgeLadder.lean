import Fto.Lower.CornerSupply
namespace Fto.Lower.EdgeLadder
open LegalEdges LegalCoordinates Fto.LocalMoveRelations
abbrev Tip := Fin 12
def Sends (w : List Move) (i j : Tip) := address w (site i) = site j
instance (w i j) : Decidable (Sends w i j) := by unfold Sends; infer_instance
theorem sends {w i j} (h : Sends w i j) (s : State) :
    row (run s w) i = row s j := by
  unfold Sends at h
  simp only [row,run_apply,h]

def Bank (n : Nat) (fixed : List Tip) : Prop :=
  ∀ s : Position, ∃ f : Fin n → Position, Function.Injective (fun i => row (f i).val) ∧
    ∀ i j, j ∈ fixed → row (f i).val j = row s.val j

theorem one (fixed : List Tip) : Bank 1 fixed := by
  intro s
  exact ⟨fun _ => s,fun i j _ => by omega,fun _ _ _ => rfl⟩

theorem extend {n m : Nat} {fixed : List Tip} {probe : Tip}
    (w : Fin m → List Move) (dest : Fin m → Tip)
    (inj : ∀ i j, dest i = dest j → i = j)
    (read : ∀ i, Sends (w i) probe (dest i))
    (keep : ∀ i, ∀ j ∈ fixed, Sends (w i) j j)
    (rest : Bank n (probe :: fixed)) : Bank (m*n) fixed := by
  intro s
  let t : Fin m → Position := fun i => ⟨_,legal_run s.property (w i)⟩
  let f := fun i => Classical.choose (rest (t i))
  have cert := fun i => Classical.choose_spec (rest (t i))
  by_cases hn : n = 0
  · subst n; exact ⟨fun i => s,fun i j _ => by omega,fun _ _ _ => rfl⟩
  haveI : NeZero n := ⟨hn⟩
  let x := fun i : Fin (m*n) => (⟨i.val / n, by
    apply (Nat.div_lt_iff_lt_mul (by omega)).mpr
    exact i.isLt⟩ : Fin m)
  let y := fun i : Fin (m*n) => Fin.ofNat n i.val
  have shows (i : Fin (m*n)) : row (f (x i) (y i)).val probe = row s.val (dest (x i)) :=
    ((cert _).2 _ probe (by simp)).trans (sends (read _) _)
  refine ⟨fun i => f (x i) (y i),?_,?_⟩
  · intro i j eq
    have hx := inj _ _ (legal_injective s.property ((shows i).symm.trans
      ((congrArg (fun r : Fin 12 → Nat => r probe) eq).trans (shows j))))
    change row (f (x i) (y i)).val = row (f (x j) (y j)).val at eq
    rw [hx] at eq
    have hy : y i = y j := (cert _).1 eq
    apply Fin.ext
    have hx' := congrArg Fin.val hx
    have hy' := congrArg Fin.val hy
    change i.val / n = j.val / n at hx'
    change i.val % n = j.val % n at hy'
    exact (Nat.mod_add_div i.val n).symm.trans (by rw [hx',hy',Nat.mod_add_div])
  · exact fun i j hj => ((cert _).2 _ j (by simp [hj])).trans (sends (keep _ _ hj) _)
end Fto.Lower.EdgeLadder
