import Fto.FamilyCertificate
import Fto.Symmetry

/-! A packed batch for orbit representatives over the solved body. The
assignment is untrusted. Each lane of the existing corner table must agree
with its proposed representative after applying a native symmetry. -/
namespace Fto.Lower.SharedPositive
open Fibre Sliced

abbrev Image := Symmetry.Relabeling
def image (a : Image) := Symmetry.act (0,a)

set_option maxHeartbeats 20000000 in
private theorem fixes : ∀ a i, image a solved i = solved i := by decide +kernel

set_option maxHeartbeats 20000000 in
private theorem blocks : ∀ (a : Image) i, 24 ≤ i.val →
    24 ≤ (Symmetry.pos (0,a) i).val := by decide +kernel

private theorem fixed_base (a : Image) (c : State) : sameBase (image a (join solved c)) solved := by
  intro i h
  have he := blocks a i h
  change Symmetry.col (0,a) (join solved c (Symmetry.pos (0,a) i)) = _
  rw [join,ite_eq_right (Nat.not_lt.mpr he)]
  exact fixes a i

def starts (reps : Rows) : Rows := fun p =>
  if p < 24 then reps p else ones 286 * solved (Fin.ofNat 60 p)

theorem start_lane (reps : Rows) (j : Fin 286) :
    lane (starts reps) j.val = join solved (lane reps j.val) := by
  funext p
  by_cases h : p.val < 24
  · simp [join,starts,lane,h]
  · simp only [join,starts,lane,h,↓reduceIte]
    rw [show Fin.ofNat 60 p.val = p from Fin.ext (Nat.mod_eq_of_lt p.isLt)]
    exact byte_repeat j.isLt ((by decide +kernel : ∀ i, solved i < 256) p)

def index (map : Nat) (i : Nat) := (map >>> (16*i)) % 65536
def rep (map : Nat) (i : Nat) := Fin.ofNat 286 (index map i / 48)
def action (map : Nat) (i : Nat) := Fin.ofNat 48 (index map i % 48)

def Check (reps : Rows) (map : Nat) (i : Fin 11520) : Prop :=
  ∀ p : Fin 24, image (action map i.val) (join solved (lane reps (rep map i.val).val))
    (Fin.ofNat 60 p.val) = corner i (Fin.ofNat 60 p.val)

theorem lift_lane {reps : Rows} {map : Nat} {i : Fin 11520} {n : Nat}
    (check : Check reps map i)
    (hit : within (lane (starts reps) (rep map i.val).val) n) :
    within (join solved (corner i)) n := by
  let c := lane reps (rep map i.val).val
  let a := action map i.val
  rw [start_lane] at hit
  have bound : ∀ j, join solved c j < 60 := by
    obtain ⟨w,_,r,e⟩ := hit
    have aux : ∀ (v : List Move) (s : State), run s v = Orbit.frame r → ∀ j, s j < 60 := by
      intro v
      induction v with
      | nil =>
        intro s hs
        change s = Orbit.frame r at hs
        rw [hs]
        exact (by decide +kernel : ∀ r j, Orbit.frame r j < 60) r
      | cons m v ih =>
        intro s hs j
        rw [← undo_step s m]
        exact ih (step s m) hs (src (inverse m) j)
    exact aux w _ e
  have eq : image a (join solved c) = join solved (corner i) := by
    funext p
    unfold join
    split
    · rename_i h
      have hp := check ⟨p.val,h⟩
      simp only [show Fin.ofNat 60 p.val = p from Fin.ext (Nat.mod_eq_of_lt p.isLt)] at hp
      exact hp
    · exact fixed_base a c p (by omega)
  rw [← eq]
  exact Symmetry.expand bound hit (0,a)

theorem covered {reps : Rows} {map : Nat}
    (check : ∀ i, Check reps map i)
    (b : Batch) (hs : b.start = starts reps) (hc : b.count = 286)
    (hg : good b = true) (hl : b.words.length ≤ 23)
    {s : State} (legal_s : legal s) (same : sameBase s solved) : within s 23 := by
  apply FamilyCertificate.family solved (by decide +kernel) _ legal_s same
  intro i
  apply lift_lane (check i)
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at hg
  have hit := replayBound b hg.2 ⟨(rep map i.val).val,by rw [hc]; exact Fin.isLt _⟩
  rw [hs] at hit
  exact weaken hit hl

#print axioms covered
end Fto.Lower.SharedPositive
