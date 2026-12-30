import Fto.PairOrbit

namespace Fto.SmallNine
open PairOrbit

/-! Bucket representative rows before transporting. The edge lookup uses the
inverse action, so each query visits one short bucket. The census still
has only one summand for each *corner* shift. -/

variable {n m : Nat} {T R E : Type}
  (c : Fin n → T → T) (d : Fin m → T → T)
  (b : R → E → List (Entry n)) (key : Fin m → R) (route : Fin m → Route n T)
  (delta : Entry n → E) (pull : Fin m → E → E)

def lookup (i : Fin m) (e : E) :=
  (b (key i) (pull i e)).map (expand (route i).act (route i).swap)

theorem complete (edges : List E) (nd : edges.Nodup)
    (hc : ∀ p, Function.Surjective (c p)) (hd : Function.Injective d)
    (valid : ∀ i, (route i).Valid c (d i))
    (src : R → T → T) (link : ∀ i, (route i).src = src (key i))
    (action : ∀ i x, pull i (delta (expand (route i).act (route i).swap x)) = delta x)
    (buckets : ∀ a e, (b a e).Nodup ∧
      ∀ x ∈ b a e, Matches c (src a) x ∧ delta x = e)
    (size : n*n ≤ ((List.finRange m).map fun i =>
      (edges.map fun e => (b (key i) e).length).sum).sum)
    (i : Fin m) (x : Entry n) (eq : Matches c (d i) x) :
    x ∈ lookup b key route pull i (delta x) := by
  let rep := fun a => edges.flatMap (b a)
  have reps : ∀ a, (rep a).Nodup ∧ ∀ y ∈ rep a, Matches c (src a) y := by
    intro a
    constructor
    · apply List.pairwise_flatMap.mpr
      refine ⟨fun e _ => (buckets a e).1, nd.imp ?_⟩
      intro e f ne u hu v hv he
      subst v
      exact ne (((buckets a e).2 u hu).2.symm.trans ((buckets a f).2 u hv).2)
    · intro y hy
      obtain ⟨e,_,he⟩ := List.mem_flatMap.mp hy
      exact ((buckets a e).2 y he).1
  have h := PairOrbit.complete c d rep key route hc hd valid src link reps
    (by simpa only [rep,List.length_flatMap,Function.comp_def] using size) i x eq
  obtain ⟨y,hy,rfl⟩ := List.mem_map.mp h
  obtain ⟨e,_,he⟩ := List.mem_flatMap.mp hy
  unfold lookup
  rw [action, ((buckets _ _).2 y he).2]
  exact List.mem_map_of_mem he

abbrev Trit := Fin 3
abbrev Vector4 := Fin 4 → Trit

def signed (s : Bool) (t : Trit) : Trit := if s then -t else t

def difference (edge : Fin n → Vector4) (x : Entry n) : Vector4 :=
  fun j => edge x.1 j - edge x.2 j

/-- Read the image of each source axis. A swap reverses the difference. -/
def unroute (axis : Fin 4 → Fin 4) (sign : Fin 4 → Bool) (swap : Bool)
    (v : Vector4) : Vector4 :=
  fun j => signed (sign j) (signed swap (v (axis j)))

theorem pullback (edge : Fin n → Vector4) (act : Fin n → Fin n)
    (axis : Fin 4 → Fin 4) (sign : Fin 4 → Bool)
    (h : ∀ p j, edge (act p) (axis j) = signed (sign j) (edge p j))
    (swap : Bool) (x : Entry n) :
    unroute axis sign swap (difference edge (expand act swap x)) = difference edge x := by
  funext j
  cases swap <;> simp only [unroute,difference,expand,Bool.false_eq_true,↓reduceIte,h]
  · exact (by decide : ∀ (s : Bool) (a b : Trit),
      signed s (signed false (signed s a - signed s b)) = a - b) _ _ _
  · exact (by decide : ∀ (s : Bool) (a b : Trit),
      signed s (signed true (signed s b - signed s a)) = a - b) _ _ _

end Fto.SmallNine
