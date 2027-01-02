import Fto.Lower.Mixed
import Fto.Lower.Witness
import Fto.CornerRows

/-!
The six-corner twist from lower/h200/twist_blocks.py. Its body agrees with
a solved frame, so the short-word check must use the corners as well.
The six opening pairs are reused from Mixed, but their suffix searches
must start at the solved body, not Mixed.start.
-/
namespace Fto.Lower.Twist
open Orbit

set_option maxHeartbeats 60000000
set_option maxRecDepth 8192

def target : State := readSite 0x2b2b2b2a2a2a292929282828272727262626252525242424232221201f1e1d1c1b1a1918030004010605070200030506010402070301070504000602

theorem reachable : legal target := by
  let w := recipe [[],[1],[9]]
  refine ⟨w,funext ?_⟩
  have check : ∀ i, solved (pull w i) = target i := by decide +kernel
  intro i
  exact (pull_run solved w i).trans (check i)

theorem base : body target = body solved :=
  funext (by decide +kernel : ∀ i, body target i = body solved i)

theorem address : corners target = corners (Fibre.corner 7664) :=
  funext (by decide +kernel : ∀ i, corners target i = corners (Fibre.corner 7664) i)

/-- Among native images returning to the solved body there is only one
distinct full state. Testing site 24 alone already suffices here. -/
theorem singleton (a : Symmetry.Index) (h : body (Symmetry.act a target) = body solved) :
    Symmetry.act a target = target := by
  have check : ∀ r : Fin 12, ∀ c : Fin 48, Symmetry.act (r,c) target 24 = solved 24 →
      ∀ i, Symmetry.act (r,c) target i = target i := by decide +kernel
  exact funext (check a.1 a.2 (congrFun h 24))

theorem pairs : PairReps (body solved) Mixed.keep := by
  have fix : ∀ gs ∈ Mixed.maps, ∀ i, body (transform gs (body solved)) i = body solved i := by
    decide +kernel
  have cover : ∀ a b, allow a b = true →
      ∃ gs ∈ Mixed.maps, Mixed.keep (turn gs a) (turn gs b) := by
    unfold Mixed.keep
    decide +kernel
  intro a b h
  obtain ⟨gs,hg,e⟩ := cover a b h
  exact ⟨gs,funext (fix gs hg),e⟩

theorem notShort : ¬ within target 1 := by
  have zero : ∀ r, ∃ i, target i ≠ frame r i := by decide +kernel
  have one : ∀ m r, ∃ i, step target m i ≠ frame r i := by decide +kernel
  rintro ⟨w,l,r,e⟩
  cases w with
  | nil =>
    obtain ⟨i,h⟩ := zero r
    exact h (congrFun e i)
  | cons m w =>
    have emp : w = [] := List.eq_nil_of_length_eq_zero (by simp at l; simp [l])
    subst w
    obtain ⟨i,h⟩ := one m r
    exact h (congrFun e i)

/-- No symmetry expansion of the output ledger is needed for this row. -/
theorem raw_iff {raw : State → Prop} :
    Expanded (body solved) raw (corners target) ↔ raw (corners target) := by
  constructor
  · rintro ⟨t,ht,bt,hit,a,fix,e⟩
    have eq : Symmetry.act a t = target := parts (fix.trans base.symm) e
    have related : Related t target := (Symmetry.orbit_iff ht).mpr ⟨a,eq⟩
    obtain ⟨u,hu⟩ := (Symmetry.orbit_iff (Symmetry.legal_labels reachable)).mp (symm ht related)
    have same : t = target := hu.symm.trans (singleton u ((congrArg body hu).trans bt))
    rwa [← same]
  · intro hit
    have ht := Symmetry.legal_labels reachable
    obtain ⟨a,e⟩ := (Symmetry.orbit_iff ht (t := target)).mp (.start rfl)
    exact ⟨target,ht,base,hit,a,by rw [e,base],by rw [e]⟩

/-- Same obligations as the paired batch checker, specialized to the solved
body. Radius 21 gives the 23-turn test. All shorter suffixes count too. -/
theorem direct {d : Nat} {raw : State → Prop} {pass : Gate}
    (safe : Safe pass)
    (trees : ∀ m n, Mixed.keep m n →
      Tree pass (fun k => raw (step (step k (inverse n)) (inverse m))) d
        (step (step (body solved) m) n) [])
    (missing : ¬ raw (corners target)) :
    ¬ within target (d+2) ∧ ¬ upper (d+2) := by
  have no : ¬ within target (d+2) := fun h =>
    missing (raw_iff.mp (pair_complete safe pairs (fun e => False.elim (notShort e))
      trees reachable base h))
  exact ⟨no,fun up => no (up target reachable)⟩

private theorem move_image (gs : List Generator) (s : State) (m : Move) :
    transform gs (step s m) = step (transform gs s) (turn gs m) := by
  induction gs generalizing s m with
  | nil => rfl
  | cons g gs ih =>
    change transform gs (act g (step s m)) = _
    rw [show act g (step s m) = step (act g s) (mv g m) from equiv g s [m]]
    exact ih _ _

/-- A single-target solver can use the same six branches without producing
a corner ledger. There is no restriction on the first move of the suffix. -/
theorem six (d : Nat) :
    within target (d+2) ↔ ∃ n ∈ ([1,3,7,9,11,15] : List Move),
      within (step (step target 0) n) d := by
  constructor
  · rintro ⟨w,l,g⟩
    obtain ⟨v,lv,e,norm⟩ := normalize target w
    rw [← e] at g
    cases v with
    | nil => exact False.elim (notShort ⟨[],by decide,g⟩)
    | cons m v =>
      cases v with
      | nil => exact False.elim (notShort ⟨[m],by simp,g⟩)
      | cons n v =>
        obtain ⟨gs,fix,first,second⟩ := pairs m n (norm [] m n v rfl)
        have eq : body target = body (body solved) := by
          rw [base]
          funext i
          by_cases h : i.val < 24 <;> simp [body,h]
        obtain ⟨a,ha⟩ := (Symmetry.orbit_iff (Symmetry.legal_labels reachable)).mp
          (transform_related gs target)
        have fixed : transform gs target = target := ha.symm.trans
          (singleton a ((congrArg body ha).trans ((transform_body gs eq).trans fix)))
        have tail : within (step (step target m) n) d :=
          ⟨v,by simp only [List.length_cons] at lv; omega,g⟩
        have hit : within (transform gs (step (step target m) n)) d :=
          Orbit.expand (fun _ he => he.symm ▸ tail) _ (transform_related gs _)
        rw [move_image,move_image,fixed,first] at hit
        exact ⟨_,second,hit⟩
  · rintro ⟨n,_,v,l,g⟩
    exact ⟨0 :: n :: v,by simp; omega,g⟩

#print axioms six
#print axioms reachable
#print axioms address
#print axioms singleton
#print axioms raw_iff
#print axioms direct
end Fto.Lower.Twist
