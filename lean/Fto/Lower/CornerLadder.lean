import Fto.Lower.FamilyRewrite
import Fto.Lower.LegalCoordinates
import Fto.Lower.LocalMoveRelations

namespace Fto.Lower.CornerLadder
open Fto.Fibre LegalCoordinates FamilyRewrite Fto.LocalMoveRelations

abbrev Tip := Fin 12
def fst (i : Tip) : Site := Fin.ofNat 60 ((0x161412100f0d0b0906040200 >>> (8*i.val)) % 256)
def snd (i : Tip) : Site := Fin.ofNat 60 ((0x171513110c0e080a07050301 >>> (8*i.val)) % 256)
def tag (s : State) (i : Tip) := (s (fst i),s (snd i))

theorem distinguish (s : Position) : Function.Injective (tag s.val) := by
  have start : ∀ i j : Tip, tag solved i = tag solved j → i = j := by decide +kernel
  have closed : ∀ m i, ∃ j, src m (fst i) = fst j ∧ src m (snd i) = snd j := by decide +kernel
  have diff : ∀ m i k, src m (fst i) = src m (fst k) → i = k := by decide +kernel
  obtain ⟨w,h⟩ := s.property
  rw [← h]
  suffices ∀ t : State, Function.Injective (tag t) → Function.Injective (tag (run t w)) from
    this solved (fun _ _ => start _ _)
  clear h
  induction w with
  | nil => exact fun _ h => h
  | cons m w ih =>
    intro t inj
    apply ih (step t m)
    intro i j eq
    obtain ⟨u,hu,hv⟩ := closed m i
    obtain ⟨v,ha,hb⟩ := closed m j
    simp only [tag,step,hu,hv,ha,hb] at eq
    have same : u = v := inj eq
    exact diff m i j (by rw [hu,ha,same])

def gen (i : Fin 4) : List Move := match i.val with
  | 0 => a ++ back b
  | 1 => b ++ back a
  | 2 => c ++ back d
  | _ => d ++ back c

def expand (w : List (Fin 4)) := w.flatMap gen

theorem stable (s : State) (w : List (Fin 4)) : sameBase (run s (expand w)) s := by
  have pair (t : State) (u v : List Move) (h : sameBase (run t u) (run t v)) :
      sameBase (run t (u ++ back v)) t := by
    rw [run_append]
    have e := preserve h (back v)
    rw [cancel] at e
    exact e
  induction w generalizing s with
  | nil => exact fun _ _ => rfl
  | cons i w ih =>
    have h : sameBase (run s (gen i)) s := by
      have f : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega
      rcases f with rfl | rfl | rfl | rfl
      · exact pair s a b (examples s).1
      · exact pair s b a (fun p hp => ((examples s).1 p hp).symm)
      · exact pair s c d (examples s).2
      · exact pair s d c (fun p hp => ((examples s).2 p hp).symm)
    rw [expand,List.flatMap_cons,run_append]
    exact fun p hp => (ih _ p hp).trans (h p hp)

def Sends (w : List (Fin 4)) (i j : Tip) : Prop :=
  address (expand w) (fst i) = fst j ∧ address (expand w) (snd i) = snd j
instance (w i j) : Decidable (Sends w i j) := by unfold Sends; infer_instance

theorem sends {w i j} (h : Sends w i j) (s : State) :
    tag (run s (expand w)) i = tag s j := by
  simp only [tag,run_apply,h.1,h.2]

def Bank (n : Nat) (fixed : List Tip) : Prop :=
  ∀ s : Position, ∃ f : Fin n → Position, Function.Injective f ∧
    (∀ i, sameBase (f i).val s.val) ∧
    ∀ i j, j ∈ fixed → tag (f i).val j = tag s.val j

theorem one (fixed : List Tip) : Bank 1 fixed := by
  intro s
  exact ⟨fun _ => s,fun i j _ => by omega,fun _ _ _ => rfl,fun _ _ _ => rfl⟩

theorem extend {n m : Nat} {fixed : List Tip} {probe : Tip}
    (w : Fin m → List (Fin 4)) (dest : Fin m → Tip)
    (inj : ∀ i j, dest i = dest j → i = j)
    (read : ∀ i, Sends (w i) probe (dest i))
    (keep : ∀ i, ∀ j ∈ fixed, Sends (w i) j j)
    (rest : Bank n (probe :: fixed)) : Bank (m*n) fixed := by
  intro s
  let t : Fin m → Position := fun i => ⟨_,legal_run s.property (expand (w i))⟩
  let f := fun i => Classical.choose (rest (t i))
  have cert := fun i => Classical.choose_spec (rest (t i))
  by_cases hn : n = 0
  · subst n; exact ⟨fun i => s,fun i j _ => by omega,fun _ _ _ => rfl,fun _ _ _ => rfl⟩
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
  · exact fun i p hp => ((cert _).2.1 _ p hp).trans (stable _ _ p hp)
  · exact fun i j hj => ((cert _).2.2 _ j (by simp [hj])).trans (sends (keep _ _ hj) _)
