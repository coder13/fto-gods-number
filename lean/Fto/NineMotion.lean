import Fto.NineIndex.Data
import Fto.SmallNine

namespace Fto.NineMotion
open Algebra SmallNine NineIndex

abbrev Point := Fin 2489
abbrev gap := difference edge

/-- An action on the exceptional shifts. Edge differences are pulled back
before the representative lookup. This makes composition contravariant. -/
structure Motion where
  act : Point → Point
  sym : Tip → Tip
  undo : Vector4 → Vector4

structure Good (a : Motion) : Prop where
  inj : Function.Injective a.act
  onto : Function.Surjective a.sym
  corner : ∀ p j, c (a.act p) (a.sym j) = a.sym (c p j)
  edges : ∀ p q, a.undo (gap (a.act p,a.act q)) = gap (p,q)

def identity : Motion := ⟨id,id,id⟩

theorem identityGood : Good identity :=
  ⟨fun _ _ h => h,fun j => ⟨j,rfl⟩,fun _ _ => rfl,fun _ _ => rfl⟩

def compose (a b : Motion) : Motion := ⟨a.act ∘ b.act, a.sym ∘ b.sym, b.undo ∘ a.undo⟩

theorem composeGood {a b : Motion} (ha : Good a) (hb : Good b) : Good (compose a b) := by
  refine ⟨ha.inj.comp hb.inj,ha.onto.comp hb.onto,?_,?_⟩
  · intro p j
    simp only [compose,Function.comp_apply,ha.corner,hb.corner]
  · intro p q
    simp only [compose,Function.comp_apply,ha.edges,hb.edges]

def pull (a : Motion) (swap : Bool) (v : Vector4) :=
  a.undo (if swap then (fun j => -v j) else v)

theorem action {a : Motion} (h : Good a) (swap : Bool) (x : PairOrbit.Entry 2489) :
    pull a swap (gap (PairOrbit.expand a.act swap x)) = gap x := by
  obtain ⟨p,q⟩ := x
  cases swap
  · exact h.edges p q
  · have rev : (fun j => -gap (a.act q,a.act p) j) = gap (a.act p,a.act q) := by
      funext j
      exact (by decide : ∀ x y : Fin 3, -(x-y) = y-x) _ _
    exact (congrArg a.undo rev).trans (h.edges p q)

structure Generator where
  image : Point → Point
  back : Point → Point
  tips : Tip → Tip
  inv : Tip → Tip
  axis : Fin 4 → Fin 4
  sign : Fin 4 → Bool

def motion (g : Generator) : Motion :=
  ⟨g.image,g.tips,unroute g.axis g.sign false⟩

def test (g : Generator) (i : Point) : Bool :=
  decide (g.back (g.image i) = i ∧
    (∀ t, c (g.image i) (g.tips t) = g.tips (c i t)) ∧
    (∀ t, edge (g.image i) (g.axis t) = signed (g.sign t) (edge i t)))

theorem generatorGood (g : Generator) (inv : ∀ t, g.tips (g.inv t) = t)
    (ok : ∀ i, test g i = true) : Good (motion g) := by
  have h := fun i => of_decide_eq_true (ok i)
  refine ⟨?_,fun t => ⟨g.inv t,inv t⟩,fun p => (h p).2.1,?_⟩
  · intro i j e
    exact (h i).1.symm.trans ((congrArg g.back e).trans (h j).1)
  · intro p q
    exact pullback edge g.image g.axis g.sign (fun i => (h i).2.2) false (p,q)

end Fto.NineMotion
