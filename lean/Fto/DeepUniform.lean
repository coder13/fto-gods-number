import Fto.SingleSide

namespace Fto.Physical.DeepUniform
open Algebra Uniform Refinement Transposed SingleSide Projection

abbrev Rows := Fin 30 → Colours → UInt32

/-- Scatter only the listed failures. No inverse rank lookup, uniqueness of
row indices, or correctness of unset padding lanes is needed. -/
def Scatter (t : Table) (rows : Rows) : Prop :=
  ∀ j z, z ∈ t.failures →
    (rows (wordOf j) (z ∘ (t.fixed j).val)).toNat.testBit (j.val % 32) = true

def live (p : Plan) (rows : Rows) (j : Fin 960) (y : Colours) :=
  (wordIntersection p (rows (wordOf j)) y).toNat.testBit (j.val % 32)

variable {t : Table} {rows : Rows} {p : Plan}

/-- Every exact sieve survivor has its own bit in the capture output.
Only forward scatter is used, even for a non-bijective later gather. -/
theorem captured (scatter : Scatter t rows) {j z}
    (hit : z ∈ sieve (exactTable t) p j) :
    z ∈ t.failures ∧ live p rows j (z ∘ (t.fixed j).val) = true := by
  let k := t.fixed j
  let y := z ∘ k.val
  let row := rows (wordOf j)
  let i := j.val % 32
  let keep := fun d w => (exactTable t).marked (w ∘ relative p k d)
  let read := fun d => row (y ∘ gather p d)
  have aux (ds : List Gather) (xs : List Colours) (b : UInt32)
      (h : z ∈ ds.foldl (fun us d => us.filter (keep d)) xs) :
      z ∈ xs ∧ (b.toNat.testBit i = true →
        (ds.foldl (fun bits d => bits &&& read d) b).toNat.testBit i = true) := by
    induction ds generalizing xs b with
    | nil => exact ⟨h,id⟩
    | cons d ds ih =>
      obtain ⟨mem,rest⟩ := ih (xs.filter (keep d)) (b &&& read d) h
      obtain ⟨old,good⟩ := List.mem_filter.mp mem
      have marked := scatter j (z ∘ relative p k d) ((exactMarked t _).mp good)
      have eq : (z ∘ relative p k d) ∘ k.val = y ∘ gather p d := by
        funext a
        simp only [relative,y,gather,Function.comp_apply,k.reverse]
      rw [eq] at marked
      refine ⟨old,fun hb => rest ?_⟩
      rw [UInt32.toNat_and,Nat.testBit_and,hb]
      exact marked
  obtain ⟨start,pass⟩ := aux p.more t.failures (row y) hit
  exact ⟨start,pass (scatter j z start)⟩

def Decodes (u : State) (t : Table) (state : Start) : Prop :=
  ∀ e : Edge, ∀ v, oriented v → sameCentre false u v →
    sameEdges (OneSide.shift u e) v →
    ∃ x c i, let s := state x (t.cornerInv c) i
             legal s ∧ Orbit.From (· = s) v

variable {u : State} {state : Start} {norm : Normalizers}

/-- Capture can overreport. Only live bits on scattered rows need refinement,
and only surviving lifts need a pointwise transfer. -/
theorem fibre32 (decode : Decodes u t state) (cert : AllShapes.Certified t norm)
    (routes : AllShapes.Routes t p state norm) (scatter : Scatter t rows)
    {qs : List Route} {miss : Route → Colours → Nat}
    (proofs : ∀ q ∈ qs, Realizes state norm q ∧ Sound norm miss q)
    (fallback : ∀ j z, z ∈ t.failures → live p rows j (z ∘ (t.fixed j).val) = true →
      ∀ r (e : Lift), let k := t.fixed j
                      let a := t.rotation r
                      let s := state (input p k a z) (inverseCorner k a) e
                      (remaining qs miss p k a z).testBit e.val = true →
                        legal s → Mixed.transferred s) : Fibre32 u := by
  apply ofStarts (t := t) (state := state) decode
  apply AllShapes.refined32 (t := exactTable t) (p := p) cert routes proofs
  intro j z hit
  obtain ⟨hz,bit⟩ := captured (p := p) scatter hit
  exact fallback j z hz bit

theorem empty32 (decode : Decodes u t state) (cert : AllShapes.Certified t norm)
    (routes : AllShapes.Routes t p state norm) (scatter : Scatter t rows)
    (zero : ∀ j z, z ∈ t.failures → live p rows j (z ∘ (t.fixed j).val) = false) :
    Fibre32 u := by
  apply fibre32 decode cert routes scatter (qs := []) (miss := fun _ _ => 0)
    (by simp)
  intro j z hz bit
  rw [zero j z hz] at bit
  contradiction

end Fto.Physical.DeepUniform
